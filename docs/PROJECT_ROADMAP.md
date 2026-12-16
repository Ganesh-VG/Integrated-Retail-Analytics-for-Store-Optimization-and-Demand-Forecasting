# Project roadmap

The guided notebook is the main deliverable. This roadmap gives each stage a purpose and a clear stopping point. Use standard methods and discuss the evidence before introducing additional complexity.

| Notebook section | Business question | Method | Completion evidence |
|---|---|---|---|
| 1. Setup and understanding | What does the dataset describe? | File inventory, sample records, row grain | Input inventory and clear scope |
| 2. Preparation | Can the files be safely combined? | Key checks, validated joins, markdown flags, calendar-based history | Quality summary, missingness table, correct features |
| 3. Time analysis | When and where do sales change? | Weekly trends, moving average, monthly and holiday comparisons | Trend/seasonality charts and store-type comparison |
| 4. Anomalies | What needs investigation? | Relative sales, Isolation Forest, past-eight-week chain check | Review queues, sensitivity, documented retain/review policy |
| 5. Segmentation | Which stores are similar? | Standardized profiles, K-means, silhouette and Davies–Bouldin | Selected group count, store assignments, profiles, trends |
| 6. Associations | Which departments surge together? | Pairwise support/confidence/lift; earlier/later check | Rule table and cross-selling pilot proposals |
| 7. Forecasting | How predictable are weekly sales? | Recent/year-ago baselines; small Random Forest; 1/13-week horizons | Validation/test metrics, row predictions, error breakdowns |
| 8. External factors | Do economic and weather inputs help? | Matched model comparison, validation shuffling, within-store correlations | Improvement table and factor sensitivity |
| 9. Future output | What would we forecast after history ends? | Refit selected approach for 1/13 weeks; add a 52-week seasonal plan and historical check | Future predictions, annual plan, recency flags, and fitted artifacts |
| 10. Actions/report | What decisions can the findings support? | Segment actions, inventory priorities, controlled pilot proposals | Final report, segment strategies, measurable success criteria |

## Work reused and corrected

Useful ideas from the original notebook include explicit day/month/year parsing, store/department/date grain, markdown missingness indicators, calendar features, exploratory charts, Isolation Forest, K-means, and department-surge associations.

The rebuild makes these changes:

- Uses workspace-relative paths in place of Colab-specific mounts.
- Distinguishes missing markdown records from confirmed zero amounts.
- Preserves negative net sales because their causes are not verified.
- Uses calendar-week joins because some series have missing weeks; a row shift does not always mean one week.
- Aggregates store sales before calculating store efficiency and store variability.
- Selects the group count using measured quality instead of hard-coding it.
- Uses direct pairwise rules to keep association analysis explainable and avoid exponential itemsets.
- Separates one-week rolling forecasts from longer-horizon forecasts and enforces origin-date availability.
- Compares external inputs with an otherwise matched model and avoids causal claims.
- Completes strategies, report generation, evidence exports, and explanation notes.

## Keep the learning manageable

Work in five sessions: (1) sections 1–3, (2) section 4, (3) sections 5–6, (4) sections 7–9, and (5) section 10 plus presentation practice. At each stage, explain the business question, the method in one or two sentences, one result, and one limitation.

The source does not define a numerical pass mark, minimum forecast accuracy, required algorithm family, specific definition of “long term,” or required slide format. This implementation uses 1-week, 13-week, and annual seasonal planning experiments. Annual planning has one 52-week historical check and cannot establish multi-year reliability. The evaluator determines the final score.
