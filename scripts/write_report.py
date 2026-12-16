"""Format the saved analysis tables into a report; no model training occurs here."""
from pathlib import Path
import json
import pandas as pd


def write_report(project_root):
    project_root = Path(project_root).resolve()
    TABLES = project_root / 'outputs' / 'tables'
    REPORTS = project_root / 'reports'

    def read(name):
        return pd.read_csv(TABLES / name)

    df = pd.read_csv(project_root / 'data' / 'sales data-set.csv')
    df['Date'] = pd.to_datetime(df['Date'], format='%d/%m/%Y')
    df['Negative_Sales'] = df['Weekly_Sales'] < 0
    all_dates = pd.DatetimeIndex(sorted(df['Date'].unique()))
    chain = read('store_week_summary.csv').groupby('Date')['Weekly_Sales'].sum().to_frame()
    chain.index = pd.to_datetime(chain.index)
    manifest = json.loads((project_root / 'outputs' / 'models' / 'manifest.json').read_text(encoding='utf-8'))
    versions = manifest['environment']
    model_manifest = manifest['forecast_models']
    review = read('anomalies_for_review.csv')
    time_review = read('time_anomalies.csv')
    sensitivity = read('anomaly_sensitivity.csv')
    holiday_summary = read('holiday_comparison.csv')
    segment_summary = read('segment_profiles.csv')
    cluster_results = read('segmentation_quality.csv')
    best_k = len(segment_summary)
    rules = read('department_association_rules.csv')
    cross_sell_pilots = read('cross_sell_pilots.csv')
    splits = read('forecast_date_splits.csv')
    validation_scores = read('forecast_validation_metrics.csv')
    test_scores = read('forecast_test_metrics.csv')
    external_comparison = read('external_factor_model_comparison.csv')
    external_impact = read('external_factor_validation_importance.csv')
    correlations = read('external_factor_correlations.csv')
    strategies = read('segment_business_strategies.csv')
    store_priorities = read('store_optimization_priorities.csv')
    annual_metrics = read('annual_planning_backtest_metrics.csv')
    annual_predictions = read('annual_planning_backtest_predictions.csv')
    annual_origin = pd.to_datetime(annual_predictions['Origin_Date'].iloc[0])
    annual_coverage = len(annual_predictions) / df['Date'].gt(annual_origin).sum()

    def markdown_table(table, decimals=3):
        # A small helper avoids requiring an extra table-formatting dependency.
        out = table.copy()
        for column in out.select_dtypes(include='number'):
            out[column] = out[column].map(lambda value: f'{value:,.{decimals}f}' if pd.notna(value) else '')
        out = out.fillna('').astype(str)
        lines = ['| ' + ' | '.join(out.columns) + ' |',
                 '| ' + ' | '.join(['---'] * len(out.columns)) + ' |']
        lines += ['| ' + ' | '.join(str(value).replace('|', '/') for value in row) + ' |'
                  for row in out.itertuples(index=False, name=None)]
        return '\n'.join(lines)
    selected_scores = test_scores.loc[test_scores['Selected_On_Validation'],
                                       ['Horizon_Weeks', 'Model', 'MAE', 'RMSE']]
    best_cluster_score = cluster_results.loc[cluster_results['Groups'].eq(best_k), 'Silhouette'].iloc[0]
    peak_date = chain['Weekly_Sales'].idxmax()
    report_parts = [
        '# Integrated Retail Analytics: project report',
        '## 1. Objective and scope',
        'Use weekly retail sales to understand store performance, identify unusual patterns, '
        'group stores, forecast sales, and propose practical inventory and marketing actions. '
        'Sales values are used as a demand proxy; customer transactions and unit demand are unavailable.',
        '## 2. Data and preparation',
        f'The sales history contains {len(df):,} observations, {df.Store.nunique()} stores, '
        f'{df.Dept.nunique()} departments, and {len(all_dates)} weeks from '
        f'{all_dates.min().date()} to {all_dates.max().date()}. '
        'Join keys and holiday flags were checked, and all sales rows were preserved. '
        f'{int(df.Negative_Sales.sum()):,} negative sales records were retained for review. '
        'Missing markdown amounts use zero placeholders with missingness indicators; '
        'unknown promotion activity is not interpreted as confirmed inactivity. '
        'Economic values are complete in the matched sales history. '
        'Forecast imputers are fitted only to training rows. Calendar joins preserve exact weekly lags.',
        '## 3. Trends and holiday patterns',
        f'The largest observed chain sales week is {peak_date.date()}, with sales of '
        f'{chain.loc[peak_date, "Weekly_Sales"]:,.2f}. '
        'Holiday averages below are descriptive and may reflect seasonality or other factors. '
        'Less than three annual cycles limits confidence in long-run seasonal patterns.',
        markdown_table(holiday_summary, 2),
        '![Sales trend](../outputs/figures/01_sales_trend.png)',
        '![Seasonality](../outputs/figures/02_seasonality_and_holidays.png)',
        '## 4. Anomalies and handling',
        f'Isolation Forest flagged {len(review):,} observations '
        f'({100 * len(review) / len(df):.2f}% of the full history) using an earlier-period fit. '
        f'The separate prior-eight-week time check flagged {len(time_review)} chain weeks. '
        'A 1% reference contamination setting is a review assumption, not accuracy. '
        'Possible holiday, recorded-markdown, and negative-sales context is exported for review. '
        'Sales are retained because no flags are verified data errors. Confirmed errors would '
        'be corrected with an audit trail; legitimate peaks and returns should remain. '
        'No anomaly precision/recall is claimed because ground-truth labels do not exist.',
        markdown_table(sensitivity, 2),
        '![Time anomalies](../outputs/figures/03_time_anomalies.png)',
        '## 5. Store segmentation',
        f'K-means selected {best_k} groups, with silhouette {best_cluster_score:.3f}. '
        'Selection compared 2–5 groups and required at least three stores in each group. '
        'Standardized store profiles include sales, variability, size, holiday ratios, '
        'recorded markdowns, and available economic/weather proxies. '
        'These are store groups, not individual customer segments, and are not forecasting inputs.',
        markdown_table(segment_summary, 3),
        '![Store groups](../outputs/figures/04_store_segments.png)',
        '![Segment trends](../outputs/figures/05_segment_trends.png)',
        '## 6. Department association analysis',
        f'{len(rules)} directional rules passed earlier-period filters; '
        f'{int(rules.Persists_Later.sum())} passed the same checks in later weeks. '
        'A surge means sales above an earlier store-department 75th percentile. '
        'Each rule uses only jointly observed store-weeks. '
        'Support >= 5%, confidence >= 40%, lift >= 1.2, and at least 200 joint observations '
        'are required. Shared seasonality can generate associations. '
        'Department IDs cannot establish product-level or same-customer purchasing.',
        markdown_table(cross_sell_pilots, 3) if len(cross_sell_pilots) else
            'No rules met the later-period checks; no cross-selling recommendation is supported.',
        '## 7. Forecasting and performance',
        'Forecasts predict each observed store-department weekly sales value 1 or 13 weeks ahead. '
        'Recent and year-ago baselines are compared with 20-tree Random Forest models. '
        'Calendar features refer to the target date; sales, markdowns, and economic/weather '
        'features refer to the forecast origin. Actual future economic readings are not used. '
        'Each model fits through the earliest origin in its block, and weekly origins then advance. '
        'Validation MAE locks the approach before final testing. Negative sales are not clipped.',
        markdown_table(splits),
        '### Validation results', markdown_table(validation_scores, 2),
        '### Final test: all compared approaches', markdown_table(test_scores, 2),
        '### Approaches selected using validation only', markdown_table(selected_scores, 2),
        'MAE and RMSE are sales-value errors. The test period is only 13 weeks; holiday '
        'coverage is limited and broader seasonal backtesting is needed before deployment. '
        'The separate annual planning baseline below adds a 52-week view; multi-year accuracy is not established.',
        '![Forecasts](../outputs/figures/06_forecast_vs_actual.png)',
        '## 8. External factors', markdown_table(external_comparison, 3),
        'Positive MAE improvement means the external-input forest had lower test error than '
        'the core forest; negative means it was worse. Model selection still uses validation. '
        'Origin-time factors may be stale at longer horizons.',
        markdown_table(external_impact, 3), markdown_table(correlations, 3),
        'Shuffling measures predictive reliance on the validation sample. '
        'Correlations, feature reliance, and model comparisons do not prove causal economic effects.',
        '![External factors](../outputs/figures/07_external_factor_importance.png)',
        '## 9. Inventory, marketing, and store optimization',
        markdown_table(strategies),
        'Use the highest-error store-department list for forecast review, and the anomaly queue '
        'for data/operational checks. Segment marketing proposals should be tested in matched '
        'stores with a control group. Cross-selling pilots require real product mappings. '
        'Track forecast MAE, stockouts, excess stock, incremental units, and incremental margin. '
        'No percentage uplift or financial return is claimed from observational analysis.',
        '### Store optimization review priorities', markdown_table(store_priorities.head(5), 3),
        'Compare sales per recorded size unit within each store segment. Low relative values '
        'justify investigating assortment, availability, or local constraints; they do not prove poor management.',
        '## 10. Future forecasts and implementation limits',
        markdown_table(pd.DataFrame(model_manifest)),
        'The machine learning/baseline outputs cover every historically observed pair for two target weeks. '
        'Review observation recency before using predictions for potentially inactive departments. '
        'No future actual sales are available, so future outputs have no performance scores. '
        'Reorder quantities and safety stock require unit sales, stock, lead times, prices, and '
        'service-level targets. Other challenges include missing promotion history, drifting '
        'economic conditions, sparse departments, limited seasonal history, and operational adoption. '
        'Start with a small pilot, confirm data definitions, collect outcomes, and monitor errors.',
        '### Annual seasonal planning projection',
        f'A predefined year-ago baseline was checked from the single origin {annual_origin.date()} '
        f'over the following 52 weeks. Observed-row coverage for previously known pairs is {annual_coverage:.2%}. '
        'The historical period overlaps other experiments; it is not an extra independent test. '
        'One annual backtest limits confidence in long-term stability.',
        markdown_table(annual_metrics, 2),
        'The same fixed policy generates a weekly plan for each of the next 52 weeks in '
        '`outputs/tables/annual_52_week_sales_plan.csv`. This seasonal scenario assumes '
        'yearly patterns repeat and does not model future economic changes, stockouts, or growth.',
        '![Annual planning check](../outputs/figures/08_annual_planning_backtest.png)',
        '## 11. Reproducibility and evidence',
        'Run `notebooks/Retail_Analytics_Guided.ipynb` from top to bottom, or use '
        '`scripts/run_notebook.py`. Source CSV files and the original notebook are preserved. '
        'Detailed tables, predictions, and review queues are in `outputs/tables/`; fitted '
        'artifacts and environment metadata are in `outputs/models/`. See '
        '`docs/EVALUATION_CHECKLIST.md` for the evaluation mapping.',
        markdown_table(pd.DataFrame([versions]))
    ]
    report_path = REPORTS / 'Project_Report.md'
    report_path.write_text('\n\n'.join(report_parts) + '\n', encoding='utf-8')
    return report_path
