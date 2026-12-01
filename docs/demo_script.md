# AutoCast AI — 3-Minute Demo Script

**Setup:** Two terminals — backend running, frontend running. Browser open to /overview.
**Rehearse once fully. Time it. Target: 2:45–3:15.**

---

## [0:00–0:20] The problem
*[Standing, no screen change]*

"We forecast monthly car registrations by country and drivetrain, and we're honest about accuracy. Most demand-forecasting demos show a pretty chart and hide the metrics. We show validation WAPE, test WAPE, and the baseline we beat."

## [0:20–0:50] Global Overview
*[Click Global Overview]*

"This is 21 years of Ember's registration data — **57 countries**, **8 drivetrains**, **33,000 rows**. Total registrations in the dataset: [X]. The latest observation is [date]. Our trained model is `autocast_global_v1`."

*[Point at sidebar]* "Health indicator shows the model is loaded and serving."

## [0:50–1:45] Demand Forecasting — the core
*[Click Demand Forecasting]*

"Let's forecast Germany's Battery Electric market — the hardest series in the dataset because of the 2023 policy shock."

*[Select DEU → Battery electric → All 12 months]*

"Here's the actual line — see the crash in January 2024? That's the Umweltbonus termination. Our model **excludes** Dec 2023 and Jan 2024 from training targets. We don't learn to predict the anomaly; we predict normal behavior and flag the anomaly separately."

*[Point at the dashed red line]*

"These are our 12-month predictions. **Test WAPE [X]%**, **validation WAPE [Y]%**. Against a Seasonal Naïve baseline at **[Z]%**, that's a **[W]% reduction in error**."

*[Point at the table below]*

"Here are the exact predicted values — h=1 through h=12, no rounding tricks."

## [1:45–2:20] AI Insights and Inventory
*[Click AI Insights → DEU + BEV]*

"Every insight is **deterministic and rule-based** — no LLM. MoM change, YoY change, 3/6/12-month forecast deltas, peak month. Every claim is derived from data the judges can audit."

*[Click Inventory]*

"This is a **synthetic demo** of how forecasts would feed reorder logic. Current stock, months of coverage, reorder quantity. The disclaimer is visible — we don't claim this is real dealer inventory. It's a demonstration of the forecast → action pipeline."

## [2:20–2:45] Data integrity and limits
*[Click Data Explorer]*

"Every number on this page comes from the backend — nothing is hard-coded. The data contract, quality report, and model card are all in `docs/`. Limitations are listed here: autoregressive only, no external drivers, Germany structural break excluded, predictions are forecasts not guarantees."

## [2:45–3:00] Close
*[Back to Global Overview]*

"One pipeline, two callers — the Flask API never reimplements feature engineering. It calls the same module training calls. That's why this is reproducible and defensible."

---

## Fallback plan

If the browser fails: keep `docs/screenshot-*.png` open in a slide deck and walk through static screenshots. If the backend fails: run the smoke test from `docs/smoke_test.md` — the failure mode will be obvious.

If a specific country/drivetrain returns no forecast (insufficient history), acknowledge it: "This series has only X months of history, so we honestly report that we cannot forecast it rather than fabricating a number."