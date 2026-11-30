"""Initialize SQLite from processed parquet + metadata. Run once per data refresh."""
import json
import random

import pandas as pd
from sqlalchemy import delete, func

from backend.config import DATA_PROCESSED, METADATA_PATH
from backend.database.db import Base, engine, SessionLocal
from backend.database.models import (
    Country, Drivetrain, HistoricalRegistration, InventoryDemo,
)


def init_schema():
    Base.metadata.create_all(engine)


def load_registrations():
    
    df = pd.read_parquet(DATA_PROCESSED / "registrations.parquet")
    df["date"] = pd.to_datetime(df["date"]).dt.date

    # Preserve the missing-observation indicator.
    if "was_missing" not in df.columns:
        df["was_missing"] = False

    df["was_missing"] = df["was_missing"].fillna(False).astype(bool)


    session = SessionLocal()
    try:
        session.execute(delete(HistoricalRegistration))
        session.execute(delete(Country))
        session.execute(delete(Drivetrain))

        # Countries
        countries = df.drop_duplicates("iso3")[
            ["iso3", "area", "continent", "ember_region",
             "is_eu", "is_oecd", "is_g20", "is_g7", "is_asean"]
        ].copy()
        first_last = df.groupby("iso3")["date"].agg(["min", "max"]).reset_index()
        first_last.columns = ["iso3", "first_date", "last_date"]
        countries = countries.merge(first_last, on="iso3")
        for _, row in countries.iterrows():
            session.add(Country(**row.to_dict()))

        # Drivetrains
        for dt in sorted(df["drivetrain"].unique()):
            session.add(Drivetrain(name=dt))

        # Registrations — bulk insert
 
        # Registrations — preserve NULL values and missing-observation flags.
        registration_cols = [
            "iso3",
            "drivetrain",
            "date",
            "registrations",
            "was_missing",
        ]

        records_df = df[registration_cols].astype(object)
        records_df = records_df.where(pd.notna(records_df), None)

        records = records_df.to_dict("records")

        session.bulk_insert_mappings(HistoricalRegistration, records)

        session.commit()
    finally:
        session.close()


def load_metadata() -> dict:
    with open(METADATA_PATH) as f:
        return json.load(f)


def generate_synthetic_inventory():
    """Demo inventory records. Clearly labeled as synthetic in all API responses."""
    session = SessionLocal()
    try:
        session.execute(delete(InventoryDemo))
        random.seed(42)

        top = (
            session.query(
                HistoricalRegistration.iso3,
                func.sum(HistoricalRegistration.registrations).label("total"),
            )
            .group_by(HistoricalRegistration.iso3)
            .order_by(func.sum(HistoricalRegistration.registrations).desc())
            .limit(20)
            .all()
        )
        top_iso3 = [r.iso3 for r in top]
        drivetrains = [d.name for d in session.query(Drivetrain).all()]

        for iso3 in top_iso3:
            for dt in drivetrains:
                avg = (
                    session.query(func.avg(HistoricalRegistration.registrations))
                    .filter(
                        HistoricalRegistration.iso3 == iso3,
                        HistoricalRegistration.drivetrain == dt,
                    )
                    .scalar()
                )
                if not avg or avg < 50:
                    continue
                months = random.uniform(1.0, 3.0)
                session.add(InventoryDemo(
                    iso3=iso3,
                    drivetrain=dt,
                    current_stock=int(avg * months),
                    lead_time_days=random.choice([30, 45, 60, 90]),
                    safety_stock=int(avg * 0.5),
                ))
        session.commit()
    finally:
        session.close()


def main():
    print("Creating schema...")
    init_schema()
    print("Loading registrations...")
    load_registrations()
    print("Generating synthetic inventory...")
    generate_synthetic_inventory()
    print("Done.")


if __name__ == "__main__":
    main()