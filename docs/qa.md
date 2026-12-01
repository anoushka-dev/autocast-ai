🤔 7. Judge Q&A Preparation (Day 2, 1 hour)
Write docs/judge_qa.md. Practice the answers out loud. The 15 most likely questions:

#	Question	Prepared answer (outline)
1	What's your test WAPE?: 	X% vs Seasonal Naïve at Z% — a W% reduction
2	Why not LSTM?: 	Data-hungry, tuning-intensive, 2–3 day setup vs 4 hours for XGBoost; not justified in the time budget
3	How do you prevent leakage?: 	Notebook 04 Cell 4 asserts: origin + horizon == target date; minimum 13 months history per origin; no NaN targets; no future in lag features
4	How do you handle missing data?: 	Structural zero vs reporting zero; series with <12 observations excluded; monthly reindex within each series' own span (never manufactured leading/trailing months)
5	What about Germany's crash?:	Real structural break (Umweltbonus); excluded from training targets; shown as a case study, not predicted away
6	Is your inventory real?:	No — synthetic, clearly labeled. Demonstrates forecast→reorder logic, not production inventory
7	Why a single global model vs per-country?: 	304 series; iso3 as ordinal categorical; per-country would overfit short series; would change for thousands
8	What does the frontend compute?:	Nothing — it's a pure API consumer; every number comes from Flask; verified via grep in acceptance checklist
9	How would this scale to 200 countries?: 	Hierarchical/global model still works; would add per-region ensemble and a forecast cache; SQLite → Postgres
10	What if a country has no data?:	API returns 400 with a clear error; frontend shows message; we never fabricate
11	Model drift / retraining?:	Ember updates monthly; we'd re-run notebooks 04+05 on a schedule; metadata records training date and data range
12	Explain SHAP / interpretability:	SHAP not implemented (deferred); we use rule-based insights that are deterministic and auditable — judges can trace every claim
13	What's the hardest part?:	Data contract — distinguishing structural from reporting zeros; documented in docs/data_quality.md
14	Why CC BY 4.0 matters:	Attribution required; we cite Ember and VehiclesDB in the UI footer and in every doc
15	What would you cut if you had 1 day?:	Inventory page (synthetic) and Market Intelligence; core deliverable is Forecast + Insights + Data Explorer