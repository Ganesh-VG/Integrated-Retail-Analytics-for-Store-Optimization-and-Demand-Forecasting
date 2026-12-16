"""Check generated evidence against raw inputs, dates, and independent formulas."""
from pathlib import Path
import hashlib
import json

import nbformat
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / 'outputs' / 'tables'


def read(name, **kwargs):
    return pd.read_csv(TABLES / name, **kwargs)


original_hashes = {
    'Integrated Retail Analytics for Store Optimization.ipynb':
        'C1EC3658DA062C5D96A14354AFDF5B00D3CA691E1B242FAD72B156ACD961D1AC',
    'data/Features data set.csv':
        '4A95FB9CDE1AD7239B52065D2CE578A057A407EF3C49AB2A95BAE4253DF8BA88',
    'data/sales data-set.csv':
        '74863777EDE90605341FB00B6AB34F218FEF83FE784ADF5330BE24B679BD408E',
    'data/stores data-set.csv':
        'EA58C4068CD855C61E9BD12D48F45B81E254D7F2D90B816B66DE2DD1DCA488DA',
}
for name, expected in original_hashes.items():
    actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest().upper()
    assert actual == expected, f'Original input changed: {name}'
print('PASS: original notebook and all three source CSV files are unchanged.')

notebook = nbformat.read(ROOT / 'notebooks' / 'Retail_Analytics_Guided.ipynb', as_version=4)
nbformat.validate(notebook)
for cell in notebook.cells:
    if cell.cell_type == 'code':
        compile(cell.source, '<notebook cell>', 'exec')
        assert cell.execution_count is not None, 'An analysis cell was not executed.'
        assert all(output.output_type != 'error' for output in cell.get('outputs', []))
print('PASS: every notebook code cell executed and has no saved error.')

raw = pd.read_csv(ROOT / 'data' / 'sales data-set.csv', parse_dates=False)
raw['Date'] = pd.to_datetime(raw['Date'], format='%d/%m/%Y')
key = ['Store', 'Dept', 'Date']
pair_count = raw.groupby(['Store', 'Dept']).ngroups
predictions = read('forecast_test_predictions.csv', parse_dates=['Date', 'Origin_Date'])
metrics = read('forecast_test_metrics.csv')
validation = read('forecast_validation_metrics.csv')
for horizon in [1, 13]:
    part = predictions.loc[predictions['Horizon_Weeks'].eq(horizon)]
    assert (part['Date'] - part['Origin_Date']).dt.days.eq(horizon * 7).all()
    matched = part.merge(raw[key + ['Weekly_Sales']], on=key,
                        validate='one_to_one', suffixes=('_output', '_raw'))
    assert len(matched) == len(part)
    np.testing.assert_allclose(matched['Weekly_Sales_output'], matched['Weekly_Sales_raw'],
                               rtol=1e-12, atol=1e-9)
    for row in metrics.loc[metrics['Horizon_Weeks'].eq(horizon)].itertuples():
        error = part['Weekly_Sales'].to_numpy() - part[row.Model].to_numpy()
        np.testing.assert_allclose(row.MAE, np.abs(error).mean(), rtol=1e-10)
        np.testing.assert_allclose(row.RMSE, np.sqrt(np.square(error).mean()), rtol=1e-10)
    best = validation.loc[validation['Horizon_Weeks'].eq(horizon)].sort_values('MAE').iloc[0]['Model']
    assert part['Selected_Model'].eq(best).all(), 'Selection does not match validation.'
splits = read('forecast_date_splits.csv', parse_dates=['Train_Through', 'Target_From', 'Target_Through'])
for row in splits.itertuples():
    assert row.Train_Through <= row.Target_From - pd.Timedelta(weeks=row.Horizon_Weeks)
    assert row.Target_From <= row.Target_Through
    if row.Block == 'Test':
        last_validation = splits.loc[(splits['Horizon_Weeks'].eq(row.Horizon_Weeks)) &
                                     splits['Block'].eq('Validation'), 'Target_Through'].iloc[0]
        assert last_validation < row.Target_From - pd.Timedelta(weeks=row.Horizon_Weeks)
print('PASS: forecast scores recompute correctly, targets preserve raw sales, and dates/selection are valid.')

future = read('future_sales_forecasts.csv', parse_dates=['Date', 'Origin_Date'])
annual = read('annual_52_week_sales_plan.csv', parse_dates=['Date', 'Origin_Date'])
assert len(future) == pair_count * 2 and len(annual) == pair_count * 52
assert not future.duplicated(key).any() and not annual.duplicated(key).any()
assert annual['Date'].nunique() == 52
assert annual['Origin_Date'].eq(raw['Date'].max()).all()
for table in [future, annual]:
    assert np.isfinite(table['Prediction']).all()
    assert table['Weeks_Since_Last_Observation'].ge(0).all()
    assert table['Date'].gt(table['Origin_Date']).all()

annual_test = read('annual_planning_backtest_predictions.csv', parse_dates=['Date', 'Origin_Date'])
assert annual_test['Origin_Date'].nunique() == 1
assert (annual_test['Date'] - annual_test['Origin_Date']).dt.days.between(7, 364).all()
old = raw[key + ['Weekly_Sales']].rename(columns={'Weekly_Sales': 'Year_Ago_Actual'})
old['Date'] += pd.Timedelta(weeks=52)
overlap = annual_test.merge(old, on=key, how='inner', validate='one_to_one')
np.testing.assert_allclose(overlap['Prediction'], overlap['Year_Ago_Actual'])
annual_scores = read('annual_planning_backtest_metrics.csv')
for row, column in zip(annual_scores.itertuples(), ['Recent_Baseline', 'Prediction']):
    error = annual_test['Weekly_Sales'] - annual_test[column]
    np.testing.assert_allclose(row.MAE, np.abs(error).mean())
    np.testing.assert_allclose(row.RMSE, np.sqrt(np.square(error).mean()))
print('PASS: future coverage, annual fixed-origin plan, and annual baseline scores are consistent.')

segments = read('store_segments.csv')
quality = read('segmentation_quality.csv')
eligible = quality.loc[quality['Smallest_Group'].ge(3)]
assert segments['Store'].nunique() == raw['Store'].nunique() == len(segments)
assert segments['Segment'].nunique() == int(eligible.sort_values('Silhouette', ascending=False).iloc[0]['Groups'])
rules = read('department_association_rules.csv')
assert rules['Support_Earlier'].ge(0.05).all()
assert rules['Confidence_Earlier'].between(0.4, 1).all()
assert rules['Lift_Earlier'].ge(1.2).all()
# Independently reconstruct the first directional rule from raw earlier data.
if len(rules):
    dates = sorted(raw['Date'].unique())
    earlier = raw.loc[raw['Date'].le(dates[-40])].copy()
    threshold = earlier.groupby(['Store', 'Dept'])['Weekly_Sales'].transform(lambda s: s.quantile(0.75))
    earlier['Surge'] = earlier['Weekly_Sales'].gt(threshold) & earlier['Weekly_Sales'].gt(0)
    rule = rules.iloc[0]
    a = earlier.loc[earlier['Dept'].eq(rule['Dept_A']), ['Store', 'Date', 'Surge']]
    b = earlier.loc[earlier['Dept'].eq(rule['Dept_B']), ['Store', 'Date', 'Surge']]
    pairs = a.merge(b, on=['Store', 'Date'], validate='one_to_one', suffixes=('_a', '_b'))
    support = (pairs['Surge_a'] & pairs['Surge_b']).mean()
    confidence = support / pairs['Surge_a'].mean()
    np.testing.assert_allclose([support, confidence, confidence / pairs['Surge_b'].mean()],
                               rule[['Support_Earlier', 'Confidence_Earlier', 'Lift_Earlier']].astype(float))
print('PASS: segmentation follows its selection rule and association statistics match raw data.')

manifest = json.loads((ROOT / 'outputs' / 'models' / 'manifest.json').read_text(encoding='utf-8'))
assert len(manifest['forecast_models']) == 3
for model in manifest['forecast_models']:
    assert (ROOT / 'outputs' / 'models' / model['Artifact']).exists()
report = (ROOT / 'reports' / 'Project_Report.md').read_text(encoding='utf-8')
for section in range(1, 12):
    assert f'## {section}.' in report
assert len(list((ROOT / 'outputs' / 'figures').glob('*.png'))) == 8
print('PASS: model artifacts, all report sections, and eight charts exist.')
print('Project evidence checks completed successfully.')
