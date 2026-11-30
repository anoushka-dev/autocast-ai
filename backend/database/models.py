"""SQLAlchemy ORM models for AutoCast AI."""
from sqlalchemy import (
    Column, String, Integer, Float, Date, Boolean, UniqueConstraint
)
from backend.database.db import Base


class Country(Base):
    __tablename__ = "countries"
    iso3 = Column(String(3), primary_key=True)
    area = Column(String, nullable=False)
    continent = Column(String)
    ember_region = Column(String)
    is_eu = Column(Boolean, default=False)
    is_oecd = Column(Boolean, default=False)
    is_g20 = Column(Boolean, default=False)
    is_g7 = Column(Boolean, default=False)
    is_asean = Column(Boolean, default=False)
    first_date = Column(Date)
    last_date = Column(Date)


class Drivetrain(Base):
    __tablename__ = "drivetrains"
    name = Column(String, primary_key=True)



class HistoricalRegistration(Base):
    __tablename__ = "historical_registrations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    iso3 = Column(String(3), nullable=False, index=True)
    drivetrain = Column(String, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)

    # Missing observations must remain NULL, not become zero.
    registrations = Column(Float, nullable=True)

    # Tracks whether a monthly observation was inserted during reindexing.
    was_missing = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        UniqueConstraint(
            "iso3",
            "drivetrain",
            "date",
            name="uq_series_date"
        ),
    )



class InventoryDemo(Base):
    __tablename__ = "inventory_demo"
    id = Column(Integer, primary_key=True, autoincrement=True)
    iso3 = Column(String(3), nullable=False, index=True)
    drivetrain = Column(String, nullable=False, index=True)
    current_stock = Column(Integer, nullable=False)
    lead_time_days = Column(Integer, default=30)
    safety_stock = Column(Integer, default=0)