# How to explain the project

Use the generated report for actual values. Explain each result in the order: **question → method → measured result → business action → limitation**. Learn one notebook section at a time.

The notebook now splits each section into small numbered steps, with no code cell longer than 15 lines. Read the explanation, run the cell, and describe the output before continuing. Use the introductory glossary for unfamiliar pandas commands. A function definition prepares a reusable task; look for its later call to see when it actually runs.

In forecasting, first work through the complete one-week example: choose past training rows, predict validation with baselines, train each forest, select by validation MAE, then refit and score the test period. The thirteen-week walkthrough repeats that same sequence. Report formatting lives in a separate helper; it performs no additional analysis.

## A short opening

“I used weekly store-department sales to study performance, identify unusual patterns, group similar stores, and predict sales. I combined three datasets, documented cleaning decisions, and compared forecasting approaches on later dates. I used the findings to propose inventory and marketing pilots. Customer transactions and unit stock data are unavailable, so those recommendations have clear limits.”

## Questions you should be able to answer

**What does one row mean?** One department in one store for one week. The prediction target is monetary weekly sales.

**Why keep negative sales?** They may represent returns or adjustments. The files do not prove they are errors. Replacing them with zero would change the target without evidence.

**Why fill missing markdowns with zero?** Zero is a computational placeholder. Separate missingness flags preserve the fact that the real value was unavailable. I do not claim that a missing value means no promotion happened.

**Why not shift rows for last week's sales?** Some series skip calendar weeks. A previous row may be several weeks earlier. I join using an exact historical date.

**What does Isolation Forest do?** It builds random splits. Unusual observations are often isolated in fewer splits. I use sales relative to each pair's earlier normal range so large departments are not flagged simply for being large.

**How accurate is anomaly detection?** There are no confirmed anomaly labels, so I cannot report valid accuracy, precision, or recall. I report review counts, sensitivity, and possible context. The 1% setting is a review assumption.

**Why can a holiday spike remain in the data?** It can be a real sales event. Statistical unusualness alone does not establish an error.

**What does K-means do?** It groups stores with similar standardized profiles. I compared 2–5 groups and chose the highest silhouette score subject to a minimum group size. Scaling keeps large-unit features from dominating distance.

**What does silhouette mean?** It compares how close a store is to its own group versus other groups. Higher generally means clearer groups. It does not prove that the groups will improve marketing results.

**Are these customer segments?** They are store segments, which the description allows. I do not have customer-level data.

**Is this real market basket analysis?** It is a department sales association proxy. A “basket” here is a store-week, and a department is included when its sales exceed an earlier typical threshold. This does not establish same-customer purchases or product-level associations.

**What do support, confidence, and lift mean?** If A and B surge together in 10 of 100 comparable store-weeks, support is 10%. If A surged in 20, confidence A → B is 10/20 = 50%. If B normally surges in 25%, lift is 50%/25% = 2. These numbers illustrate definitions; they are not project results.

**How were the rules checked?** Thresholds and rules come from earlier weeks. I check the same rules in later weeks, report sample sizes, and exclude unobserved department-week records pair by pair. Common seasonality may still explain the relationship.

**Why compare baselines?** They show whether the machine learning approach adds value beyond simple recent-sales or year-ago predictions. A more complex model is not automatically better.

**What is Random Forest?** It averages predictions from several decision trees trained on different samples. Each tree splits records by their input features. Averaging reduces dependence on a single tree. The project keeps the model small rather than adding multiple advanced model families.

**What are the forecast horizons?** The models predict sales one week ahead and thirteen weeks ahead. A separate annual planning baseline repeats last year's same-week sales across the next 52 weeks. It has one historical annual check and does not demonstrate multi-year accuracy.

**What is the forecast origin?** The date when I make the prediction. For a target 13 weeks later, the model can use sales, markdowns, and economic information observed by the origin, plus the known target calendar. It cannot use actual economic or weather measurements from that future week.

**How is forecasting evaluated?** Models use earlier dates for fitting. A validation block chooses the approach by MAE. After a gap that allows 13-week validation outcomes to become available, a final test block measures performance. Weekly forecast origins advance during scoring; this is not one fixed-origin prediction of the whole test block.

**Why is the validation training cutoff earlier for the 13-week model?** The first validation target must be predicted thirteen weeks earlier. Training labels have to be available at that earlier origin. The same rule is enforced for testing.

**What are MAE and RMSE?** MAE is the average absolute forecast error. RMSE penalizes larger mistakes more strongly. Both use the same sales-value units as the target; lower is better.

**Did economic factors help?** Read `external_factor_model_comparison.csv`. A positive improvement means the forest using external inputs had lower test MAE than the otherwise matched forest. A negative value means it performed worse. Do not promise improvement before reading the result.

**Does factor importance prove impact?** It shows how much the model relies on a variable for prediction on the validation sample. It does not prove that changing that variable causes sales to change.

**What do the future outputs cover?** The selected models predict two target weeks: one and thirteen weeks after the last observed sales week. The separate annual baseline covers each of the next 52 weeks. All historically observed pairs are included, with flags identifying missing origin observations and stale histories. Future outputs have no known actuals or accuracy scores.

**Can these forecasts set exact stock orders?** They predict sales value, not product units. Stock orders also require unit demand, current stock, prices, lead times, and service targets.

**How would you implement the recommendations?** Start with a small set of matched stores, verify department activity and product mappings, test an offer or replenishment change with a control group, and track stockouts, excess inventory, forecast errors, and incremental margin.

## Final presentation path

1. Business objective and data scope.
2. Preparation decisions and important data limitations.
3. Main trend/holiday findings and anomaly examples.
4. Store groups and their practical differences.
5. One department association with support, confidence, lift, and its limitation.
6. Baselines, forecast dates, selected approaches, and final test MAE/RMSE.
7. External-factor findings.
8. Specific business actions, pilot success measures, and implementation challenges.

Before presenting, rehearse the date-split table using one actual target/origin pair from the prediction output. Keep measured findings separate from proposed business actions.
