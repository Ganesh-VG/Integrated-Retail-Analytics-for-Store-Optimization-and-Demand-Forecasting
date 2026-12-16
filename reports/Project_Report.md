# Integrated Retail Analytics: project report

## 1. Objective and scope

Use weekly retail sales to understand store performance, identify unusual patterns, group stores, forecast sales, and propose practical inventory and marketing actions. Sales values are used as a demand proxy; customer transactions and unit demand are unavailable.

## 2. Data and preparation

The sales history contains 421,570 observations, 45 stores, 81 departments, and 143 weeks from 2010-02-05 to 2012-10-26. Join keys and holiday flags were checked, and all sales rows were preserved. 1,285 negative sales records were retained for review. Missing markdown amounts use zero placeholders with missingness indicators; unknown promotion activity is not interpreted as confirmed inactivity. Economic values are complete in the matched sales history. Forecast imputers are fitted only to training rows. Calendar joins preserve exact weekly lags.

## 3. Trends and holiday patterns

The largest observed chain sales week is 2010-12-24, with sales of 80,931,415.60. Holiday averages below are descriptive and may reflect seasonality or other factors. Less than three annual cycles limits confidence in long-run seasonal patterns.

| Holiday_Type | Avg_Store_Weekly_Sales | Store_Weeks | Distinct_Weeks |
| --- | --- | --- | --- |
| Labor Day | 1,042,427.29 | 135.00 | 3.00 |
| Regular week | 1,041,256.38 | 5,985.00 | 133.00 |
| Super Bowl | 1,079,127.99 | 135.00 | 3.00 |
| Thanksgiving | 1,471,273.43 | 90.00 | 2.00 |
| Year-end holiday | 960,833.11 | 90.00 | 2.00 |

![Sales trend](../outputs/figures/01_sales_trend.png)

![Seasonality](../outputs/figures/02_seasonality_and_holidays.png)

## 4. Anomalies and handling

Isolation Forest flagged 3,632 observations (0.86% of the full history) using an earlier-period fit. The separate prior-eight-week time check flagged 7 chain weeks. A 1% reference contamination setting is a review assumption, not accuracy. Possible holiday, recorded-markdown, and negative-sales context is exported for review. Sales are retained because no flags are verified data errors. Confirmed errors would be corrected with an audit trail; legitimate peaks and returns should remain. No anomaly precision/recall is claimed because ground-truth labels do not exist.

| Reference_Tail_Percent | All_History_Flagged |
| --- | --- |
| 0.50 | 1,625.00 |
| 1.00 | 3,632.00 |
| 2.00 | 10,388.00 |

![Time anomalies](../outputs/figures/03_time_anomalies.png)

## 5. Store segmentation

K-means selected 2 groups, with silhouette 0.328. Selection compared 2–5 groups and required at least three stores in each group. Standardized store profiles include sales, variability, size, holiday ratios, recorded markdowns, and available economic/weather proxies. These are store groups, not individual customer segments, and are not forecasting inputs.

| Segment | Stores | Avg_Weekly_Sales | Sales_Per_Size_Unit | Sales_Variability | Holiday_Ratio | Avg_Recorded_Markdown | Avg_Unemployment | Avg_Temperature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Segment 1 | 11.000 | 430,341.772 | 10.006 | 0.096 | 1.026 | 3,645.132 | 8.147 | 69.236 |
| Segment 2 | 34.000 | 1,246,460.588 | 8.001 | 0.144 | 1.090 | 22,080.781 | 7.951 | 57.890 |

![Store groups](../outputs/figures/04_store_segments.png)

![Segment trends](../outputs/figures/05_segment_trends.png)

## 6. Department association analysis

1612 directional rules passed earlier-period filters; 651 passed the same checks in later weeks. A surge means sales above an earlier store-department 75th percentile. Each rule uses only jointly observed store-weeks. Support >= 5%, confidence >= 40%, lift >= 1.2, and at least 200 joint observations are required. Shared seasonality can generate associations. Department IDs cannot establish product-level or same-customer purchasing.

| Dept_A | Dept_B | Support_Earlier | Confidence_Earlier | Lift_Earlier | Support_Later | Confidence_Later | Lift_Later | Proposed_Action | Success_Measure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 33.000 | 24.000 | 0.206 | 0.822 | 3.269 | 0.157 | 0.772 | 3.676 | Identify actual products in these departments; test a paired offer with a control group | Incremental units and margin, after markdown cost |
| 24.000 | 33.000 | 0.206 | 0.818 | 3.269 | 0.157 | 0.749 | 3.676 | Identify actual products in these departments; test a paired offer with a control group | Incremental units and margin, after markdown cost |
| 92.000 | 90.000 | 0.185 | 0.738 | 2.954 | 0.370 | 0.705 | 1.706 | Identify actual products in these departments; test a paired offer with a control group | Incremental units and margin, after markdown cost |
| 90.000 | 92.000 | 0.185 | 0.738 | 2.954 | 0.370 | 0.895 | 1.706 | Identify actual products in these departments; test a paired offer with a control group | Incremental units and margin, after markdown cost |
| 16.000 | 56.000 | 0.177 | 0.699 | 2.788 | 0.225 | 0.714 | 2.179 | Identify actual products in these departments; test a paired offer with a control group | Incremental units and margin, after markdown cost |

## 7. Forecasting and performance

Forecasts predict each observed store-department weekly sales value 1 or 13 weeks ahead. Recent and year-ago baselines are compared with 20-tree Random Forest models. Calendar features refer to the target date; sales, markdowns, and economic/weather features refer to the forecast origin. Actual future economic readings are not used. Each model fits through the earliest origin in its block, and weekly origins then advance. Validation MAE locks the approach before final testing. Negative sales are not clipped.

| Horizon_Weeks | Block | Train_Through | Target_From | Target_Through |
| --- | --- | --- | --- | --- |
| 1.000 | Validation | 2012-01-27 | 2012-02-03 | 2012-04-27 |
| 1.000 | Test | 2012-07-27 | 2012-08-03 | 2012-10-26 |
| 13.000 | Validation | 2011-11-04 | 2012-02-03 | 2012-04-27 |
| 13.000 | Test | 2012-05-04 | 2012-08-03 | 2012-10-26 |

### Validation results

| Horizon_Weeks | Model | MAE | RMSE |
| --- | --- | --- | --- |
| 1.00 | Recent sales | 1,933.58 | 4,458.26 |
| 1.00 | Year-ago sales | 1,982.74 | 4,446.12 |
| 1.00 | Forest: core | 1,565.90 | 3,639.83 |
| 1.00 | Forest: external | 1,561.09 | 3,653.63 |
| 13.00 | Recent sales | 4,542.82 | 13,253.66 |
| 13.00 | Year-ago sales | 2,002.44 | 4,476.91 |
| 13.00 | Forest: core | 2,015.99 | 4,294.61 |
| 13.00 | Forest: external | 2,061.40 | 4,451.48 |

### Final test: all compared approaches

| Horizon_Weeks | Model | Selected_On_Validation | MAE | RMSE |
| --- | --- | --- | --- | --- |
| 1.00 | Recent sales | False | 1,516.40 | 3,434.61 |
| 1.00 | Year-ago sales | False | 1,678.93 | 3,613.01 |
| 1.00 | Forest: core | False | 1,224.44 | 2,652.36 |
| 1.00 | Forest: external | True | 1,224.64 | 2,655.05 |
| 13.00 | Recent sales | False | 2,762.16 | 6,091.23 |
| 13.00 | Year-ago sales | True | 1,681.67 | 3,613.96 |
| 13.00 | Forest: core | False | 1,576.79 | 3,169.15 |
| 13.00 | Forest: external | False | 1,585.65 | 3,232.44 |

### Approaches selected using validation only

| Horizon_Weeks | Model | MAE | RMSE |
| --- | --- | --- | --- |
| 1.00 | Forest: external | 1,224.64 | 2,655.05 |
| 13.00 | Year-ago sales | 1,681.67 | 3,613.96 |

MAE and RMSE are sales-value errors. The test period is only 13 weeks; holiday coverage is limited and broader seasonal backtesting is needed before deployment. The separate annual planning baseline below adds a 52-week view; multi-year accuracy is not established.

![Forecasts](../outputs/figures/06_forecast_vs_actual.png)

## 8. External factors

| Horizon_Weeks | Forest: core | Forest: external | MAE_Improvement_Percent |
| --- | --- | --- | --- |
| 1.000 | 1,224.444 | 1,224.643 | -0.016 |
| 13.000 | 1,576.794 | 1,585.648 | -0.562 |

Positive MAE improvement means the external-input forest had lower test error than the core forest; negative means it was worse. Model selection still uses validation. Origin-time factors may be stale at longer horizons.

| Factor | MAE_Increase_When_Shuffled | Repeat_Std |
| --- | --- | --- |
| Fuel_Price | 5.533 | 0.785 |
| Unemployment | 2.352 | 1.725 |
| Temperature | 0.115 | 0.309 |
| CPI | -1.218 | 0.881 |

| Factor | Within_Store_Correlation |
| --- | --- |
| Temperature | -0.104 |
| Fuel_Price | -0.042 |
| CPI | 0.019 |
| Unemployment | -0.050 |

Shuffling measures predictive reliance on the validation sample. Correlations, feature reliance, and model comparisons do not prove causal economic effects.

![External factors](../outputs/figures/07_external_factor_importance.png)

## 9. Inventory, marketing, and store optimization

| Segment | Stores | Inventory_Action | Marketing_Action | Markdown_Context | Pilot_Measures | Implementation_Challenge |
| --- | --- | --- | --- | --- | --- | --- |
| Segment 1 | 11.000 | Use smaller replenishment trials and monitor excess stock. Use a regular replenishment review cycle and monitor exceptions. | Pilot store-segment offers around scheduled holiday peaks. Compare similar stores with and without the offer; recorded markdowns do not establish ROI. Trial a small targeted markdown and measure margin against a control group. | Mean recorded markdown: 3,645.13 | Stockout rate, excess stock, forecast MAE, incremental margin | Requires unit demand, stock, price, margin, and lead-time data |
| Segment 2 | 34.000 | Prioritize availability checks for high-volume departments. Review forecasts and buffers weekly because sales are relatively variable. | Pilot store-segment offers around scheduled holiday peaks. Compare similar stores with and without the offer; recorded markdowns do not establish ROI. Review larger recorded markdown amounts and pilot a lower-cost targeted offer. | Mean recorded markdown: 22,080.78 | Stockout rate, excess stock, forecast MAE, incremental margin | Requires unit demand, stock, price, margin, and lead-time data |

Use the highest-error store-department list for forecast review, and the anomaly queue for data/operational checks. Segment marketing proposals should be tested in matched stores with a control group. Cross-selling pilots require real product mappings. Track forecast MAE, stockouts, excess stock, incremental units, and incremental margin. No percentage uplift or financial return is claimed from observational analysis.

### Store optimization review priorities

| Store | Segment | Type | Sales_Per_Size_Unit | Relative_To_Segment_Mean | Review_Action |
| --- | --- | --- | --- | --- | --- |
| 9.000 | Segment 1 | B | 4.323 | 0.432 | Review availability, assortment, and local constraints against segment peers |
| 15.000 | Segment 2 | B | 5.037 | 0.630 | Review availability, assortment, and local constraints against segment peers |
| 33.000 | Segment 1 | A | 6.547 | 0.654 | Review availability, assortment, and local constraints against segment peers |
| 21.000 | Segment 2 | B | 5.394 | 0.674 | Review availability, assortment, and local constraints against segment peers |
| 25.000 | Segment 2 | B | 5.517 | 0.690 | Review availability, assortment, and local constraints against segment peers |

Compare sales per recorded size unit within each store segment. Low relative values justify investigating assortment, availability, or local constraints; they do not prove poor management.

## 10. Future forecasts and implementation limits

| Horizon_Weeks | Selected_Approach | Train_Through | Future_Target | Artifact |
| --- | --- | --- | --- | --- |
| 1.000 | Forest: external | 2012-10-26 | 2012-11-02 | forecast_1_week.joblib |
| 13.000 | Year-ago sales | 2012-10-26 | 2013-01-25 | forecast_13_week.joblib |
| 52.000 | Predefined seasonal planning baseline | 2012-10-26 | Each of the next 52 weeks | annual_planning_baseline.joblib |

The machine learning/baseline outputs cover every historically observed pair for two target weeks. Review observation recency before using predictions for potentially inactive departments. No future actual sales are available, so future outputs have no performance scores. Reorder quantities and safety stock require unit sales, stock, lead times, prices, and service-level targets. Other challenges include missing promotion history, drifting economic conditions, sparse departments, limited seasonal history, and operational adoption. Start with a small pilot, confirm data definitions, collect outcomes, and monitor errors.

### Annual seasonal planning projection

A predefined year-ago baseline was checked from the single origin 2011-10-28 over the following 52 weeks. Observed-row coverage for previously known pairs is 99.62%. The historical period overlaps other experiments; it is not an extra independent test. One annual backtest limits confidence in long-term stability.

| Approach | MAE | RMSE |
| --- | --- | --- |
| Fixed-origin recent sales | 3,349.31 | 8,469.07 |
| Fixed-origin year-ago sales | 1,886.84 | 4,163.14 |

The same fixed policy generates a weekly plan for each of the next 52 weeks in `outputs/tables/annual_52_week_sales_plan.csv`. This seasonal scenario assumes yearly patterns repeat and does not model future economic changes, stockouts, or growth.

![Annual planning check](../outputs/figures/08_annual_planning_backtest.png)

## 11. Reproducibility and evidence

Run `notebooks/Retail_Analytics_Guided.ipynb` from top to bottom, or use `scripts/run_notebook.py`. Source CSV files and the original notebook are preserved. Detailed tables, predictions, and review queues are in `outputs/tables/`; fitted artifacts and environment metadata are in `outputs/models/`. See `docs/EVALUATION_CHECKLIST.md` for the evaluation mapping.

| python | pandas | numpy | scikit-learn |
| --- | --- | --- | --- |
| 3.11.5 | 2.2.3 | 2.1.1 | 1.5.2 |
