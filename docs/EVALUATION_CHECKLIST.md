# Requirements and evaluation checklist

This maps stated requirements to implemented sections and generated evidence. “Implemented” means the analysis exists and executes; it does not mean an evaluator has accepted it or that a performance threshold has been met.

## Project description: all ten components

| Requirement | Notebook sections | Evidence under `outputs/` or `reports/` |
|---|---|---|
| Sales anomalies across stores and departments | 4 | `tables/anomalies_for_review.csv`, `anomalies_by_store.csv`, `anomalies_by_department.csv` |
| Investigate possible anomaly causes | 3–4 | Holiday, markdown, negative-sales, and economic context in the review queue; explanations are provisional |
| Anomaly handling strategy | 2, 4 | Original sales retained; structured checks, missingness handling, review actions and confirmation field |
| Time trends, seasonality, holidays, time anomalies | 3–5 | `figures/01_sales_trend.png`, `02_seasonality_and_holidays.png`, `03_time_anomalies.png`, `tables/time_anomalies.csv`, segment trends |
| Missing data, especially markdowns | 2 | `tables/missing_values_before_handling.csv`, data-quality summary, missingness indicators |
| Useful new features | 2, 7 | Calendar, holiday type, markdown flags, exact calendar sales history, four-week mean, origin-time factors |
| Segment stores/departments and interpret trends | 5 | `tables/store_segments.csv`, `segment_profiles.csv`, `segment_weekly_trends.csv` |
| Infer associations and propose cross-selling | 6, 10 | `tables/department_association_rules.csv`, `cross_sell_pilots.csv`; explicitly a department co-surge proxy |
| Forecast weekly sales for each store/department | 7, 9 | `tables/forecast_test_predictions.csv`, `future_sales_forecasts.csv`, `models/forecast_*_week.joblib` |
| Incorporate store/dept, CPI, unemployment, fuel, climate | 7–8 | Categorical IDs and store attributes; origin-time external factors; model comparison and sensitivity |
| Explore short and long-term forecasting | 7, 9 | 1-week and 13-week models; a separate 52-week seasonal plan and fixed-origin historical check; multi-year accuracy not established |
| Personalized marketing and tailored inventory | 10 | `tables/segment_business_strategies.csv`, `inventory_review_priorities.csv`, `cross_sell_pilots.csv` |
| Assess segment homogeneity/separation | 5 | `tables/segmentation_quality.csv`: silhouette, Davies–Bouldin, within-group spread, group sizes |
| Comprehensive strategy and real-world challenges | 10 | `reports/Project_Report.md`: actions, pilot measures, missing operational inputs, limitations |

## Evaluation criteria: all seven weighted areas

| Weight | Area | Implemented evidence | What to explain |
|---|---|---|---|
| 20% | Data analysis and preprocessing | Sections 1–4; data inventory, quality/missingness tables, calendar-based features, anomaly review | Grain, join validation, missing markdown assumptions, why negatives/peaks are retained |
| 30% | Machine learning modeling and techniques | Sections 4, 5, 7–9; Isolation Forest, K-means, Random Forest and baselines; chronological metrics | Why each model fits its task; origins/splits; MAE/RMSE; anomaly-label limits |
| 15% | Market basket analysis and segmentation | Sections 5–6; segment profiles/quality, rules, later-period checks | Stores vs customers, departments vs products, support/confidence/lift and limits |
| 10% | Application of external factors | Sections 7–8; matched forest comparison, shuffle sensitivity, within-store correlations | Whether inputs help prediction; availability at origin; association vs causation |
| 10% | Strategy and real-world application | Section 10; segment actions, inventory priorities, pilot proposals | What action follows which finding, feasibility, required operational data, success measures |
| 10% | Code quality and documentation | Numbered notebook; helper functions; README; roadmap; dictionary; explanation guide; runner | How to rerun, deterministic seed, readable stages, assumptions and file responsibilities |
| 5% | Presentation and reporting | Report, eight charts, summaries and explanation guide | Findings, evaluation results, practical meaning and honest limits |

## Four required deliverables

- Detailed report: `reports/Project_Report.md`.
- Sales forecasting and anomaly models: `outputs/models/`, with forecast environment/metadata in `manifest.json`.
- Segmentation and market basket insights: notebook sections 5–6; profiles, rules, and pilots in `outputs/tables/`.
- Supporting code and visualizations: the guided notebook, runner, and `outputs/figures/`.

## Metrics and evidence boundaries

- Forecasts: validation MAE selects the approach; final test MAE and RMSE report performance. Error breakdowns cover store-department and holiday status. Test results are not used to switch the selected approach.
- Segmentation: compare 2–5 groups; maximize silhouette among solutions with at least three stores per group. Also report Davies–Bouldin and within-group spread.
- Anomalies: report flag counts/rates, context, review actions, and sensitivity to the assumed reference tail. Accuracy/precision/recall require verified labels, which are absent.
- Associations: report support, confidence, lift, sample size, and persistence in later weeks. There are no transaction-level labels for basket accuracy.
- Long-term planning: a predefined seasonal baseline projects each of the next 52 weeks and is checked over one historical annual period. The period overlaps other experiments and is not an independent extra test. Fewer than three annual cycles limits confidence in long-term accuracy.
- Economic factors and marketing: measured associations and predictive improvements do not establish causal effects or realized financial returns.
