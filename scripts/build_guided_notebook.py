"""Regenerate the beginner notebook. Running this clears its displayed outputs."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
cells = []

def md(source):
    cells.append(nbf.v4.new_markdown_cell(source.strip()))

def code(source, supporting=False, environment_check=False):
    cell = nbf.v4.new_code_cell(source.strip())
    if supporting:
        cell.metadata['tags'] = ['supporting-code']
    if environment_check:
        cell.metadata['tags'] = ['environment-check']
    cells.append(cell)

md(r'''
# Integrated Retail Analytics: a guided project

**Goal:** understand store performance, find unusual sales, group similar stores,
forecast weekly sales, and turn the results into practical actions.

Read the explanation before each code cell. Run the notebook from top to bottom.
Each section answers a project requirement. See `docs/EVALUATION_CHECKLIST.md`
for the complete mapping and `docs/EXPLANATION_GUIDE.md` for presentation notes.

| Section | Question |
|---|---|
| [1. Setup and data understanding](#section-1) | What data do we have? |
| [2. Cleaning and features](#section-2) | How do we make the data usable? |
| [3. Sales over time](#section-3) | What trends, seasons, and holiday patterns appear? |
| [4. Anomalies](#section-4) | Which observations need investigation? |
| [5. Store segmentation](#section-5) | Which stores behave similarly? |
| [6. Department associations](#section-6) | Which departments have strong sales together? |
| [7. Forecasting](#section-7) | How well can we predict sales 1 and 13 weeks ahead? |
| [8. External factors](#section-8) | Do economic and weather information improve forecasts? |
| [9. Future forecasts](#section-9) | What would we predict after the available sales history? |
| [10. Actions and report](#section-10) | What should the business do with these findings? |

**Scope:** one row describes one store, department, and week. Sales are monetary
values, not unit demand. There are no customer IDs, transaction baskets, product
names, geographic identifiers, stock levels, or profit margins. Strategies are
proposals supported by historical patterns; they are not proven business gains.
''')

md(r'''
## How to use this beginner version

Use the chapter links above to work through **one numbered section at a time**. Each small step has a purpose,
a short code cell, and guidance on its output. Run cells in order: later cells
use tables created earlier. A cell defining a function teaches Python a reusable
task; the task runs when we call its name later.

| Code you will see | Plain meaning |
|---|---|
| `df` | Our combined sales table |
| `table['Column']` | Select one column |
| `table.loc[condition]` | Keep rows that satisfy a condition |
| `groupby(...).agg(...)` | Group similar rows and summarize them |
| `merge(...)` | Join tables using matching keys |
| `display(...)` | Show a table so we can inspect it |
| `fillna(value)` | Replace a missing value with the chosen placeholder |
| `.eq()`, `.gt()`, `.ge()`, `.lt()`, `.le()` | Column comparisons: `==`, `>`, `>=`, `<`, `<=` |
| `assert ...` | Stop if an important data check fails |
| `def name(...):` | Define a reusable task |
| `model.fit(...)` / `model.predict(...)` | Learn from past data / make a prediction |

Some steps are marked **Supporting step**. They save files or format the report;
the business reasoning and all analysis remain in the notebook. Use each
**Pause and explain** prompt to practise before continuing.
''')

md(r'''
<a id="section-1"></a>

## 1. Setup and data understanding

We use pandas for tables, matplotlib for charts, and scikit-learn for three
standard methods: Isolation Forest, K-means, and Random Forest. The only required
inputs are the three CSV files already in `data/`. Paths work from either the
project root or the `notebooks/` folder.
''')

md(r'''
### 1.0 Check the selected Python environment

In VS Code, click **Select Kernel** at the top right of the notebook, choose
**Python Environments**, then choose the project's **.venv (Python 3.12)**.
It may also appear as **Retail Analytics (.venv, Python 3.12)**.
The interpreter path should end with `.venv\Scripts\python.exe`.

Run this small check before importing analysis packages. Python environments
have separate packages, so a notebook can fail even when a different Python
installation has everything it needs. If you change kernels, restart and run
the notebook from the beginning.
''')

code(r'''
import sys
from importlib.util import find_spec
print('Python executable:', sys.executable)
print('Python version:', sys.version.split()[0])
required_modules = ['joblib', 'numpy', 'pandas', 'matplotlib', 'sklearn', 'IPython']
missing_modules = [name for name in required_modules if find_spec(name) is None]
if missing_modules:
    raise RuntimeError(
        'Missing packages: ' + ', '.join(missing_modules)
        + '\nIn VS Code, select the project .venv (Python 3.12) kernel,'
        + ' then restart the kernel and run all cells.'
    )
print('Package check passed. Continue to the imports below.')
''', environment_check=True)

md(r'''
### 1.1 Import table and chart tools

These imports provide tools for reading tables, doing calculations, and drawing charts.
''')

code(r'''
import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "2")
from pathlib import Path
import json
import platform
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import sklearn
from IPython.display import display, Markdown
''', supporting=False)

md(r'''
### 1.2 Import the three modeling methods

Isolation Forest finds unusual records, K-means groups stores, and Random Forest predicts sales. The remaining tools prepare inputs and measure quality.
''')

code(r'''
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
''', supporting=False)

md(r'''
### 1.3 Find the project folder

Find the folder containing the supplied data. This works from the project root or the notebooks folder.
''')

code(r'''
ROOT = Path.cwd().resolve()
if not (ROOT / 'data' / 'sales data-set.csv').exists():
    ROOT = ROOT.parent
assert (ROOT / 'data' / 'sales data-set.csv').exists(), 'Open this project first.'
print('Project folder:', ROOT)
''', supporting=False)

md(r'''
### 1.4 Set output folders

Create places to save tables, figures, models, and the report. SEED keeps model randomness repeatable.
''')

code(r'''
TABLES = ROOT / 'outputs' / 'tables'
FIGURES = ROOT / 'outputs' / 'figures'
MODELS = ROOT / 'outputs' / 'models'
REPORTS = ROOT / 'reports'
for folder in [TABLES, FIGURES, MODELS, REPORTS]:
    folder.mkdir(parents=True, exist_ok=True)
SEED = 42
plt.rcParams.update({'figure.figsize': (11, 4), 'axes.grid': True, 'grid.alpha': 0.2})
''', supporting=False)

md(r'''
### 1.5 Define two saving shortcuts

A function avoids repeating the same saving commands. save_table writes a CSV; save_chart saves and displays the current figure.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
def save_table(table, filename):
    table.to_csv(TABLES / filename, index=False)
def save_chart(filename):
    plt.tight_layout()
    plt.savefig(FIGURES / filename, dpi=140, bbox_inches='tight')
    plt.show()
    plt.close()
''', supporting=True)

md(r'''
### 1.6 Record package versions

These versions help us reproduce the run on another computer.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
versions = {'python': platform.python_version(), 'pandas': pd.__version__,
            'numpy': np.__version__, 'scikit-learn': sklearn.__version__}
print('Project:', ROOT)
print('Environment:', versions)
''', supporting=True)

md(r'''
### 1.7 Read the three CSV files

Keep the three source tables separate until we check how they fit together.

**What to look for:** Each sales row is one store, department, and week.
''')

code(r'''
sales = pd.read_csv(ROOT / 'data' / 'sales data-set.csv')
features = pd.read_csv(ROOT / 'data' / 'Features data set.csv')
stores = pd.read_csv(ROOT / 'data' / 'stores data-set.csv')
display(sales.head())
''', supporting=False)

md(r'''
### 1.8 Convert dates and holiday flags

Read dates as day/month/year. Map TRUE and FALSE explicitly to boolean values.
''')

code(r'''
for table in [sales, features]:
    table['Date'] = pd.to_datetime(table['Date'], format='%d/%m/%Y', errors='raise')
    # Explicitly map the documented values, rather than treating strings as truthy.
    table['IsHoliday'] = table['IsHoliday'].astype(str).str.upper().map(
        {'TRUE': True, 'FALSE': False})
    assert table['IsHoliday'].notna().all(), 'Unexpected holiday value.'
print(sales[['Date', 'IsHoliday']].dtypes)
''', supporting=False)

md(r'''
### 1.9 Inspect table sizes and sample rows

Check the number of records and the meaning of one row before joining tables.

**What to look for:** The files have different row meanings: store, store-week, and store-department-week.
''')

code(r'''
inventory = pd.DataFrame([
    {'File': 'sales data-set.csv', 'Rows': len(sales), 'Grain': 'Store / Dept / week'},
    {'File': 'Features data set.csv', 'Rows': len(features), 'Grain': 'Store / week'},
    {'File': 'stores data-set.csv', 'Rows': len(stores), 'Grain': 'Store'},
])
display(inventory)
display(sales.head(), features.head(), stores.head())
save_table(inventory, 'input_inventory.csv')
''', supporting=False)

md(r'''
**Read the data correctly:** the feature file extends beyond the sales file.
Missing CPI or unemployment in those later feature-only weeks must not be
reported as missing sales-history data. Markdowns are store-week values: adding
them repeatedly across departments would overstate the recorded amount.
''')

md(r'''
**Pause and explain:** What does one sales row represent? Which column will we predict?
''')

md(r'''
<a id="section-2"></a>

## 2. Cleaning and feature engineering

**Question:** can we join the files without duplicating or losing sales records?

We check keys, dates, missing values, and holiday agreement before joining. A
duplicate key stops the analysis so it can be investigated. We keep negative
sales because they may be net returns or adjustments; the dataset does not
confirm the cause. Missing markdown amounts become a numerical placeholder of
zero **with missingness indicators retained**. Zero does not establish that no
promotion occurred. Economic values used by forecasting are imputed from the
training data only, if needed.
''')

md(r'''
### 2.1 Check keys and essential values

The key identifies a unique sales record. These checks stop accidental duplicate joins or invalid core values.
''')

code(r'''
KEY = ['Store', 'Dept', 'Date']
assert not sales.duplicated(KEY).any(), 'Investigate duplicate sales keys.'
assert not features.duplicated(['Store', 'Date']).any(), 'Duplicate feature keys.'
assert not stores.duplicated('Store').any(), 'Duplicate store keys.'
assert sales[['Store', 'Dept', 'Date', 'Weekly_Sales']].notna().all().all()
assert np.isfinite(sales['Weekly_Sales']).all()
assert stores['Size'].gt(0).all()
print('Key and essential-value checks passed.')
''', supporting=False)

md(r'''
### 2.2 Join sales to store-week features

Add economic, weather, and markdown information using Store and Date. many_to_one means many department rows can match one store-week.
''')

code(r'''
df = sales.merge(features, on=['Store', 'Date'], how='left',
                 suffixes=('', '_feature'), validate='many_to_one', indicator=True)
assert df['_merge'].eq('both').all(), 'A sales row has no matching feature row.'
assert df['IsHoliday'].eq(df['IsHoliday_feature']).all(), 'Holiday disagreement.'
''', supporting=False)

md(r'''
### 2.3 Add store attributes

Join store size and type. Check that the joins preserved every sales row.
''')

code(r'''
df = df.drop(columns=['_merge', 'IsHoliday_feature']).merge(
    stores, on='Store', how='left', validate='many_to_one', indicator=True)
assert df['_merge'].eq('both').all(), 'A store is missing from the store file.'
df = df.drop(columns='_merge').sort_values(KEY).reset_index(drop=True)
assert len(df) == len(sales)
print('Rows after joining:', len(df))
''', supporting=False)

md(r'''
### 2.4 Measure missing values

Count missing values before changing them, and express the counts as percentages.

**What to look for:** Most missing values belong to the five markdown fields.
''')

code(r'''
missing = df.isna().sum().rename_axis('Column').reset_index(name='Missing_Rows')
missing['Missing_Percent'] = 100 * missing['Missing_Rows'] / len(df)
display(missing.loc[missing['Missing_Rows'].gt(0)].round(2))
save_table(missing, 'missing_values_before_handling.csv')
''', supporting=False)

md(r'''
### 2.5 Remember which markdown values were missing

Create 1/0 flags before filling values. A missing markdown is unknown; it is not confirmed zero activity.
''')

code(r'''
MARKDOWNS = [f'MarkDown{i}' for i in range(1, 6)]
for column in MARKDOWNS:
    df[column + '_Missing'] = df[column].isna().astype(int)
df['Markdown_Record_Available'] = df[MARKDOWNS].notna().any(axis=1).astype(int)
''', supporting=False)

md(r'''
### 2.6 Fill placeholders and flag negative sales

Sum recorded markdown values, use zero for unavailable components, and flag negative sales for review. Keep the original sales amounts.
''')

code(r'''
df['Recorded_Markdown_Total'] = df[MARKDOWNS].fillna(0).sum(axis=1)
df[MARKDOWNS] = df[MARKDOWNS].fillna(0)
df['Negative_Sales'] = df['Weekly_Sales'].lt(0)
display(df[['Weekly_Sales', 'Negative_Sales', 'Recorded_Markdown_Total']].head())
''', supporting=False)

md(r'''
### 2.7 Add calendar features

Month, week number, year, and holiday type describe when sales happen.
''')

code(r'''
df['Month'] = df['Date'].dt.month
df['WeekOfYear'] = df['Date'].dt.isocalendar().week.astype(int)
df['Year'] = df['Date'].dt.year
df['Holiday_Type'] = np.where(df['IsHoliday'], df['Month'].map(
    {2: 'Super Bowl', 9: 'Labor Day', 11: 'Thanksgiving', 12: 'Year-end holiday'}),
    'Regular week')
all_dates = pd.DatetimeIndex(sorted(df['Date'].unique()))
display(df[['Date', 'Month', 'WeekOfYear', 'Holiday_Type']].head())
''', supporting=False)

md(r'''
### 2.8 Summarize data quality

Record the sales-history coverage and count negative, zero, and interrupted weekly histories.
''')

code(r'''
quality = pd.DataFrame({
    'Check': ['Sales rows', 'Stores', 'Departments', 'Store-department series',
              'Sales weeks', 'Negative sales retained', 'Zero sales retained',
              'Gaps longer than one calendar week'],
    'Value': [len(df), df['Store'].nunique(), df['Dept'].nunique(),
              df.groupby(['Store', 'Dept']).ngroups, len(all_dates),
              int(df['Negative_Sales'].sum()), int(df['Weekly_Sales'].eq(0).sum()),
              int(df.groupby(['Store', 'Dept'])['Date'].diff().gt(pd.Timedelta(weeks=1)).sum())]
})
display(quality)
print('Sales history:', all_dates.min().date(), 'to', all_dates.max().date())
save_table(quality, 'data_quality_summary.csv')
''', supporting=False)

md(r'''
**Useful features:** month/week capture seasonality; holiday type identifies
scheduled events; size/type describe the store; markdown indicators preserve
uncertainty; historical sales provide recent and yearly reference values.

For store efficiency we divide **total store-week sales** by the store's size.
Individual department areas and physical size units are not supplied, so we call
this sales per recorded size unit. We do not use the target week's sales or
target-derived efficiency as a forecasting input.
''')

md(r'''
### 2.9 Build one row per store-week

Sum department sales once per store-week. Store-week features use their first repeated value, which prevents counting the same markdown once for every department.
''')

code(r'''
store_weeks = df.groupby(['Store', 'Date'], as_index=False).agg(
    Weekly_Sales=('Weekly_Sales', 'sum'), Size=('Size', 'first'), Type=('Type', 'first'),
    IsHoliday=('IsHoliday', 'first'), Holiday_Type=('Holiday_Type', 'first'),
    Recorded_Markdown_Total=('Recorded_Markdown_Total', 'first'),
    Markdown_Record_Available=('Markdown_Record_Available', 'first'),
    Temperature=('Temperature', 'first'), Fuel_Price=('Fuel_Price', 'first'),
    CPI=('CPI', 'first'), Unemployment=('Unemployment', 'first'))
store_weeks['Sales_Per_Size_Unit'] = store_weeks['Weekly_Sales'] / store_weeks['Size']
save_table(store_weeks, 'store_week_summary.csv')
display(store_weeks.head())
''', supporting=False)

md(r'''
### 2.10 Create a complete weekly calendar

Give each store-department its own column and include every Friday. A missing record stays missing; it does not become zero sales.

**What to look for:** Each row is a calendar week; columns represent store-department pairs.
''')

code(r'''
sales_grid = df.pivot(index='Date', columns=['Store', 'Dept'], values='Weekly_Sales')
sales_grid = sales_grid.reindex(pd.date_range(all_dates.min(), all_dates.max(), freq='W-FRI'))
sales_grid.index.name = 'Date'
display(sales_grid.iloc[:4, :4])
''', supporting=False)

md(r'''
### 2.11 Calculate a recent four-week average

rolling(4) looks at four calendar rows. Convert the result back to a normal table for later date-based joins.
''')

code(r'''
rolling_grid = sales_grid.rolling(4, min_periods=1).mean()
rolling_history = rolling_grid.stack(['Store', 'Dept'], future_stack=True).rename(
    'Recent_4W_Mean').reset_index()
history = df[KEY + ['Weekly_Sales']].merge(rolling_history, on=KEY, how='left',
                                           validate='one_to_one')
display(history.head())
''', supporting=False)

md(r'''
**Pause and explain:** Why is missing promotion information different from confirmed zero? Why do we use actual dates for historical sales?
''')

md(r'''
<a id="section-3"></a>

## 3. Sales trends, seasonality, and holidays

**Question:** how do sales change over time, across stores, and around holidays?

We compare weekly totals and a four-week moving average, average weekly sales
by calendar month, holiday types, and store types. Month comparisons use average
weekly sales because years contain different numbers of observed months/weeks.
The history has fewer than three full annual cycles, so annual patterns remain
tentative. Holiday differences are associations, not proof of holiday effects.
''')

md(r'''
### 3.1 Calculate total weekly sales

Add stores together and calculate a four-week moving average to make the broad trend easier to see.
''')

code(r'''
chain = store_weeks.groupby('Date')['Weekly_Sales'].sum().to_frame()
chain['Trend_4W'] = chain['Weekly_Sales'].rolling(4, min_periods=1).mean()
chain['IsHoliday'] = store_weeks.groupby('Date')['IsHoliday'].first()
display(chain.head())
''', supporting=False)

md(r'''
### 3.2 Plot the weekly trend

The line shows chain sales. The moving average smooths short changes; orange points identify supplied holiday weeks.

**What to look for:** Describe one peak and one quieter period; do not assume every peak is an error.
''')

code(r'''
fig, ax = plt.subplots()
ax.plot(chain.index, chain['Weekly_Sales'] / 1e6, label='Weekly sales')
ax.plot(chain.index, chain['Trend_4W'] / 1e6, label='4-week average', linewidth=2)
holiday_dates = chain.index[chain['IsHoliday']]
ax.scatter(holiday_dates, chain.loc[holiday_dates, 'Weekly_Sales'] / 1e6,
           color='darkorange', label='Holiday week', zorder=3)
ax.set(title='Chain sales over time', ylabel='Weekly sales (millions)', xlabel='Week')
ax.legend()
save_chart('01_sales_trend.png')
''', supporting=False)

md(r'''
### 3.3 Summarize month, holiday, and store type

Compare average weekly sales, rather than raw monthly totals with unequal numbers of observed weeks.
''')

code(r'''
monthly = chain.assign(Month=chain.index.month).groupby('Month')['Weekly_Sales'].agg(
    ['mean', 'count']).reset_index()
holiday_summary = store_weeks.groupby('Holiday_Type', as_index=False).agg(
    Avg_Store_Weekly_Sales=('Weekly_Sales', 'mean'), Store_Weeks=('Weekly_Sales', 'size'),
    Distinct_Weeks=('Date', 'nunique'))
type_summary = store_weeks.groupby('Type', as_index=False).agg(
    Avg_Store_Weekly_Sales=('Weekly_Sales', 'mean'),
    Avg_Sales_Per_Size_Unit=('Sales_Per_Size_Unit', 'mean'))
display(holiday_summary.round(2), type_summary.round(2))
''', supporting=False)

md(r'''
### 3.4 Plot seasonal and holiday patterns

Use the two summaries to inspect recurring calendar patterns and differences between holiday types.
''')

code(r'''
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].bar(monthly['Month'], monthly['mean'] / 1e6)
axes[0].set(title='Seasonality: mean chain weekly sales', xlabel='Month', ylabel='Millions')
axes[0].set_xticks(range(1, 13))
axes[1].barh(holiday_summary['Holiday_Type'], holiday_summary['Avg_Store_Weekly_Sales'] / 1e6)
axes[1].set(title='Holiday comparison', xlabel='Mean store weekly sales (millions)')
save_chart('02_seasonality_and_holidays.png')
''', supporting=False)

md(r'''
### 3.5 Save the comparison tables

These tables provide the numbers used in the report.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
save_table(monthly, 'monthly_seasonality.csv')
save_table(holiday_summary, 'holiday_comparison.csv')
save_table(type_summary, 'store_type_comparison.csv')
''', supporting=True)

md(r'''
**Pause and explain:** What does the holiday comparison show? Why does an observed difference not prove the holiday caused it?
''')

md(r'''
<a id="section-4"></a>

## 4. Anomaly detection and handling

**Question:** which sales observations deserve review, and what might explain them?

Isolation Forest flags observations that are easy to separate from ordinary
patterns. We express sales relative to each store-department's historical median
and spread so a naturally large department is not automatically unusual.
Reference statistics and the detector use an earlier historical period only.
A separate time check compares chain sales with the previous eight weeks.

The 1% setting is a review-budget assumption, not a measured error rate. We
check sensitivity at 0.5%, 1%, and 2%. There are no verified anomaly labels, so
precision, recall, and accuracy cannot honestly be calculated. The review table
shows holiday, markdown, and economic context; these are possible explanations.
''')

md(r'''
### 4.1 Choose an earlier reference period

Use earlier data to define the usual sales range for each store-department. The median is the middle value; Q25 and Q75 mark the middle half of observations.
''')

code(r'''
reference_end = all_dates[-40]
reference = df.loc[df['Date'].le(reference_end)]
group_stats = reference.groupby(['Store', 'Dept'])['Weekly_Sales'].agg(
    Median='median', Q25=lambda s: s.quantile(0.25), Q75=lambda s: s.quantile(0.75))
anomaly_data = df.merge(group_stats, on=['Store', 'Dept'], how='left', validate='many_to_one')
display(group_stats.head())
''', supporting=False)

md(r'''
### 4.2 Express sales relative to their usual range

Subtract the reference median and divide by a stable spread. This lets us compare unusual behavior across differently sized departments.
''')

code(r'''
fallback_median = reference['Weekly_Sales'].median()
center = anomaly_data['Median'].fillna(fallback_median)
spread = (anomaly_data['Q75'] - anomaly_data['Q25']).fillna(reference['Weekly_Sales'].std())

minimum_spread = np.maximum(center.abs() * 0.1, 1)
spread = np.maximum(spread, minimum_spread)
anomaly_data['Relative_Sales'] = (anomaly_data['Weekly_Sales'] - center) / spread
display(anomaly_data[['Store', 'Dept', 'Weekly_Sales', 'Median', 'Relative_Sales']].head())
''', supporting=False)

md(r'''
### 4.3 Select anomaly inputs

Use relative sales plus available markdown and holiday context. The reference mask selects only earlier rows for fitting.
''')

code(r'''
anomaly_columns = ['Relative_Sales', 'Recorded_Markdown_Total',
                   'Markdown_Record_Available', 'IsHoliday']
anomaly_X = anomaly_data[anomaly_columns].astype(float)
reference_mask = anomaly_data['Date'].le(reference_end)
''', supporting=False)

md(r'''
### 4.4 Fit Isolation Forest and flag records

Train the detector on the reference period, then score the history. Higher scores are more unusual. The 1% setting is a review assumption.
''')

code(r'''
detector = IsolationForest(n_estimators=80, contamination=0.01,
                           random_state=SEED, n_jobs=2)
detector.fit(anomaly_X.loc[reference_mask])
anomaly_data['Anomaly_Score'] = -detector.score_samples(anomaly_X)
anomaly_data['Sales_Anomaly'] = detector.predict(anomaly_X) == -1
print('Records flagged:', anomaly_data['Sales_Anomaly'].sum())
''', supporting=False)

md(r'''
### 4.5 Check sensitivity to the review threshold

Repeat the cutoff calculation for 0.5%, 1%, and 2% reference tails. Compare workload, rather than calling these percentages accuracy.
''')

code(r'''
reference_scores = anomaly_data.loc[reference_mask, 'Anomaly_Score']
sensitivity_rows = []
for tail in [0.005, 0.01, 0.02]:
    cutoff = reference_scores.quantile(1 - tail)
    count = int((anomaly_data['Anomaly_Score'] > cutoff).sum())
    sensitivity_rows.append({'Reference_Tail_Percent': tail * 100, 'All_History_Flagged': count})
sensitivity = pd.DataFrame(sensitivity_rows)
save_table(sensitivity, 'anomaly_sensitivity.csv')
display(sensitivity)
''', supporting=False)

md(r'''
### 4.6 Prepare a review table

Select flagged rows with the context needed to investigate them.
''')

code(r'''
review = anomaly_data.loc[anomaly_data['Sales_Anomaly'], KEY + [
    'Weekly_Sales', 'Anomaly_Score', 'Relative_Sales', 'IsHoliday', 'Holiday_Type',
    'Recorded_Markdown_Total', 'Markdown_Record_Available', 'Negative_Sales',
    'CPI', 'Unemployment', 'Fuel_Price', 'Temperature']].copy()
''', supporting=False)

md(r'''
### 4.7 Add possible explanations and handling actions

Record possible holiday, markdown, or negative-sales context. These are review clues, not confirmed causes.

**What to look for:** Sales remain unchanged; a reviewer can record a confirmed cause later.
''')

code(r'''
review['Possible_Context'] = np.select(
    [review['Negative_Sales'], review['IsHoliday'], review['Recorded_Markdown_Total'].gt(0)],
    ['Negative net sales: review returns/adjustments', 'Scheduled holiday week',
     'Positive recorded markdown amount'], default='No explanation established')
review['Handling'] = 'Retain original sales; review before changing'
review['Reviewer_Confirmed_Cause'] = ''
review = review.sort_values('Anomaly_Score', ascending=False)
save_table(review, 'anomalies_for_review.csv')
display(review.head(10))
''', supporting=False)

md(r'''
### 4.8 Check unusual chain-level weeks

Compare each week with the previous eight weeks. shift(1) keeps the current week out of its own reference range.
''')

code(r'''
past_mean = chain['Weekly_Sales'].shift(1).rolling(8, min_periods=8).mean()
past_std = chain['Weekly_Sales'].shift(1).rolling(8, min_periods=8).std()
chain['Time_Z_Score'] = (chain['Weekly_Sales'] - past_mean) / past_std.replace(0, np.nan)
chain['Time_Anomaly'] = chain['Time_Z_Score'].abs().gt(3)
time_review = chain.loc[chain['Time_Anomaly']].reset_index()
display(time_review)
''', supporting=False)

md(r'''
### 4.9 Save store and department review summaries

Export the time flags and summarize record-level flags by store and department.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
save_table(time_review, 'time_anomalies.csv')
save_table(review.groupby('Store', as_index=False).agg(
    Flags=('Anomaly_Score', 'size')), 'anomalies_by_store.csv')
save_table(review.groupby('Dept', as_index=False).agg(
    Flags=('Anomaly_Score', 'size')), 'anomalies_by_department.csv')
''', supporting=True)

md(r'''
### 4.10 Plot the flagged weeks

Read time flags alongside holiday and seasonal patterns; the time rule alone does not establish an error.
''')

code(r'''
fig, ax = plt.subplots()
ax.plot(chain.index, chain['Weekly_Sales'] / 1e6, label='Chain weekly sales')
flag_dates = chain.index[chain['Time_Anomaly']]
ax.scatter(flag_dates, chain.loc[flag_dates, 'Weekly_Sales'] / 1e6,
           color='crimson', label='Outside prior 8-week reference', zorder=3)
ax.set(title='Time-based review flags', ylabel='Weekly sales (millions)', xlabel='Week')
ax.legend()
save_chart('03_time_anomalies.png')
''', supporting=False)

md(r'''
### 4.11 Save the fitted anomaly detector

Keep the fitted detector and its reference statistics for reproducibility.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
joblib.dump({'detector': detector, 'reference_statistics': group_stats,
             'reference_end': reference_end, 'columns': anomaly_columns,
             'fallback_median': fallback_median,
             'fallback_spread': reference['Weekly_Sales'].std()},
            MODELS / 'anomaly_detector.joblib', compress=3)
''', supporting=True)

md(r'''
**Handling decision:** we found statistical review flags, not confirmed data
errors. Retain the sales values and export a review queue. Preserve legitimate
holiday/promotion peaks, check returns and adjustments, and correct a value
only with supporting evidence. Missing markdown placeholders and indicators
are used consistently downstream. No blanket clipping or removal is applied.

The chain time check can flag normal seasonality. Read it alongside the holiday
and seasonal charts, and use store/department review tables for investigation.
''')

md(r'''
**Pause and explain:** Explain one flagged observation using its context. Why should a legitimate sales peak stay in the data?
''')

md(r'''
<a id="section-5"></a>

## 5. Store segmentation and quality evaluation

**Question:** can similar stores share inventory and marketing approaches?

We group stores, because individual customer data is absent. Each store has one
profile based on total weekly sales, variability, size, holidays, recorded
markdowns, and available economic/weather proxies. Markdown averages use weeks
with at least one recorded markdown value; they do not establish promotion ROI.

K-means groups similar profiles. Standardization puts the features on comparable
scales. We compare 2–5 groups and choose the highest silhouette score among
solutions with at least three stores per group. Silhouette measures within-group
similarity and between-group separation; higher is better. Davies–Bouldin is a
second check, where lower is better. These are descriptive full-history groups
and are not used as forecasting inputs.
''')

md(r'''
### 5.1 Create one profile per store

Summarize average sales, variability, size, and external conditions at the store level.
''')

code(r'''
profiles = store_weeks.groupby('Store').agg(
    Type=('Type', 'first'), Size=('Size', 'first'),
    Avg_Weekly_Sales=('Weekly_Sales', 'mean'), Sales_Std=('Weekly_Sales', 'std'),
    Avg_Unemployment=('Unemployment', 'mean'), Avg_CPI=('CPI', 'mean'),
    Avg_Temperature=('Temperature', 'mean'),
    Sales_Per_Size_Unit=('Sales_Per_Size_Unit', 'mean'))
profiles['Sales_Variability'] = profiles['Sales_Std'] / profiles['Avg_Weekly_Sales']
display(profiles.head())
''', supporting=False)

md(r'''
### 5.2 Add holiday and recorded-markdown patterns

Calculate a descriptive holiday-to-ordinary sales ratio and average recorded markdown amount.
''')

code(r'''
holiday_means = store_weeks.groupby(['Store', 'IsHoliday'])['Weekly_Sales'].mean().unstack()
profiles['Holiday_Ratio'] = holiday_means[True] / holiday_means[False]
profiles['Avg_Recorded_Markdown'] = store_weeks.loc[
    store_weeks['Markdown_Record_Available'].eq(1)].groupby('Store')['Recorded_Markdown_Total'].mean()
display(profiles[['Holiday_Ratio', 'Avg_Recorded_Markdown']].head())
''', supporting=False)

md(r'''
### 5.3 Put profile features on comparable scales

Fill any missing profile input with its median, then standardize features so large measurement units do not dominate distance.
''')

code(r'''
cluster_columns = ['Size', 'Avg_Weekly_Sales', 'Sales_Variability', 'Holiday_Ratio',
                   'Avg_Recorded_Markdown', 'Avg_Unemployment', 'Avg_CPI', 'Avg_Temperature']
cluster_preparation = Pipeline([('impute', SimpleImputer(strategy='median')),
                                ('scale', StandardScaler())])
cluster_X = cluster_preparation.fit_transform(profiles[cluster_columns])
''', supporting=False)

md(r'''
### 5.4 Compare two to five groups

Fit K-means for each candidate group count. Record separation, within-group spread, and the smallest group size.
''')

code(r'''
cluster_models, cluster_results = {}, []
for k in range(2, 6):
    model = KMeans(n_clusters=k, n_init=20, random_state=SEED)
    labels = model.fit_predict(cluster_X)
    cluster_models[k] = model
    cluster_results.append({'Groups': k, 'Silhouette': silhouette_score(cluster_X, labels),
                            'Davies_Bouldin': davies_bouldin_score(cluster_X, labels),
                            'Within_Group_Spread': model.inertia_,
                            'Smallest_Group': int(pd.Series(labels).value_counts().min())})
cluster_results = pd.DataFrame(cluster_results)
display(cluster_results.round(3))
''', supporting=False)

md(r'''
### 5.5 Choose the group count

Require at least three stores per group, then choose the highest silhouette score. Assign the selected labels to stores.
''')

code(r'''
eligible = cluster_results.loc[cluster_results['Smallest_Group'].ge(3)]
assert not eligible.empty, 'Review clustering: no solution has adequate group sizes.'
best_k = int(eligible.sort_values('Silhouette', ascending=False).iloc[0]['Groups'])
cluster_model = cluster_models[best_k]
profiles['Cluster'] = cluster_model.labels_
print('Selected groups:', best_k)
''', supporting=False)

md(r'''
### 5.6 Give the groups readable names

Name groups in increasing order of average weekly sales, so the labels have a stable interpretation.
''')

code(r'''
ordered = profiles.groupby('Cluster')['Avg_Weekly_Sales'].mean().sort_values().index
segment_names = {label: f'Segment {i + 1}' for i, label in enumerate(ordered)}
profiles['Segment'] = profiles['Cluster'].map(segment_names)
profiles = profiles.reset_index()
''', supporting=False)

md(r'''
### 5.7 Describe and save the groups

Use real sales and business features to explain how the chosen groups differ.

**What to look for:** Compare sales volume, variability, holiday ratio, and recorded markdowns.
''')

code(r'''
segment_summary = profiles.groupby('Segment', as_index=False).agg(
    Stores=('Store', 'size'), Avg_Weekly_Sales=('Avg_Weekly_Sales', 'mean'),
    Sales_Per_Size_Unit=('Sales_Per_Size_Unit', 'mean'),
    Sales_Variability=('Sales_Variability', 'mean'), Holiday_Ratio=('Holiday_Ratio', 'mean'),
    Avg_Recorded_Markdown=('Avg_Recorded_Markdown', 'mean'),
    Avg_Unemployment=('Avg_Unemployment', 'mean'), Avg_Temperature=('Avg_Temperature', 'mean'))
display(cluster_results.round(3), segment_summary.round(3))
print('Selected groups:', best_k)
save_table(cluster_results, 'segmentation_quality.csv')
save_table(profiles, 'store_segments.csv')
save_table(segment_summary, 'segment_profiles.csv')
''', supporting=False)

md(r'''
### 5.8 Plot segmentation quality and store profiles

The left chart compares quality scores. The right chart shows two original features to help describe the groups.
''')

code(r'''
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].plot(cluster_results['Groups'], cluster_results['Silhouette'], marker='o')
axes[0].set(title='Segmentation quality', xlabel='Number of groups', ylabel='Silhouette score')
axes[0].set_xticks(cluster_results['Groups'])
for segment, subset in profiles.groupby('Segment'):
    axes[1].scatter(subset['Avg_Weekly_Sales'] / 1e6, subset['Sales_Variability'],
                    label=segment, s=55)
axes[1].set(title='Store profiles: two original features',
            xlabel='Mean store weekly sales (millions)', ylabel='Sales variability')
axes[1].legend()
save_chart('04_store_segments.png')
''', supporting=False)

md(r'''
### 5.9 Calculate and plot segment trends

Attach each store group to the weekly totals, then compare how the groups move through time.
''')

code(r'''
segment_trends = store_weeks.merge(profiles[['Store', 'Segment']], on='Store',
                                   validate='many_to_one').groupby(
    ['Date', 'Segment'], as_index=False)['Weekly_Sales'].mean()
fig, ax = plt.subplots()
for segment, subset in segment_trends.groupby('Segment'):
    ax.plot(subset['Date'], subset['Weekly_Sales'] / 1e6, label=segment)
ax.set(title='Segment-specific sales trends', xlabel='Week',
        ylabel='Mean store weekly sales (millions)')
ax.legend()
save_chart('05_segment_trends.png')
save_table(segment_trends, 'segment_weekly_trends.csv')
''', supporting=False)

md(r'''
### 5.10 Save the segmentation model

Save the preparation steps, fitted K-means model, and group names.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
joblib.dump({'preparation': cluster_preparation, 'model': cluster_model,
             'columns': cluster_columns, 'segment_names': segment_names},
            MODELS / 'store_segmentation.joblib', compress=3)
''', supporting=True)

md(r'''
**Pause and explain:** What makes the groups different? Why are these store segments, and what does silhouette measure?
''')

md(r'''
<a id="section-6"></a>

## 6. Market basket proxy: department sales associations

**Question:** which departments tend to have strong sales in the same store-week?

There are no transaction baskets or product names. We therefore define a
**department surge** as positive sales above that store-department's earlier
75th percentile. A store-week is our comparison unit. We calculate simple
one-department-to-one-department association rules, rather than complex itemsets.
Missing department records are excluded pair by pair; absence is not zero sales.

- **Support:** fraction of jointly observed store-weeks where both departments surge.
- **Confidence A → B:** fraction of A's surge weeks where B also surges.
- **Lift:** confidence divided by B's usual surge rate; above 1 suggests association.

Thresholds are learned on the earlier period. Rules require at least 200 joint
observations, 5% support, 40% confidence, and 1.2 lift there. We then check them
on later weeks using the same thresholds. Common holidays can explain co-surges;
these rules suggest cross-selling pilots, not proven same-basket purchases.
''')

md(r'''
### 6.1 Identify unusually strong department weeks

Use each pair’s earlier 75th percentile as the threshold. Only positive sales above that threshold count as a surge.
''')

code(r'''
thresholds = reference.groupby(['Store', 'Dept'])['Weekly_Sales'].quantile(0.75).rename('Q75')
association_data = df[KEY + ['Weekly_Sales']].merge(
    thresholds, on=['Store', 'Dept'], how='left', validate='many_to_one')
association_data['Surge'] = np.where(
    association_data['Q75'].notna(),
    (association_data['Weekly_Sales'].gt(association_data['Q75']) &
     association_data['Weekly_Sales'].gt(0)).astype(float), np.nan)
display(association_data[['Store', 'Dept', 'Date', 'Weekly_Sales', 'Q75', 'Surge']].head())
''', supporting=False)

md(r'''
### 6.2 Understand one directional rule

This function calculates A-to-B support, confidence, and lift from weeks where both departments were observed. It does not infer a shared customer basket.
''')

code(r'''
def one_department_rule(basket, department_a, department_b):
    comparable = basket[[department_a, department_b]].dropna()
    if comparable.empty:
        return None
    surge_a = comparable[department_a] == 1
    surge_b = comparable[department_b] == 1
    if surge_a.sum() == 0 or surge_b.sum() == 0:
        return None
    both_surge = surge_a & surge_b
    support = both_surge.mean()
    confidence = both_surge.sum() / surge_a.sum()
    lift = confidence / surge_b.mean()
    return {'Dept_A': department_a, 'Dept_B': department_b,
            'Joint_Observations': len(comparable), 'Support': support,
            'Confidence': confidence, 'Lift': lift}
''', supporting=False)

md(r'''
### 6.3 Define how to check all department pairs

Create a store-week table, then apply the same three formulas to each directional department pair.
''')

code(r'''
def pair_rule_metrics(part):
    basket = part.pivot(index=['Store', 'Date'], columns='Dept', values='Surge')
    rows = []
    for department_a in basket.columns:
        for department_b in basket.columns:
            if department_a == department_b:
                continue
            rule = one_department_rule(basket, department_a, department_b)
            if rule is not None:
                rows.append(rule)
    return pd.DataFrame(rows)
''', supporting=False)

md(r'''
### 6.4 Measure rules in earlier and later weeks

Use the same earlier thresholds in both periods. Later data checks whether earlier associations persist.
''')

code(r'''
early_rules = pair_rule_metrics(association_data.loc[association_data['Date'].le(reference_end)])
later_rules = pair_rule_metrics(association_data.loc[association_data['Date'].gt(reference_end)])
''', supporting=False)

md(r'''
### 6.5 Keep adequately supported earlier rules

Require enough observations plus minimum support, confidence, and lift. These filters are set before examining later persistence.
''')

code(r'''
discovered = early_rules.loc[(early_rules['Joint_Observations'] >= 200) &
                             (early_rules['Support'] >= 0.05) &
                             (early_rules['Confidence'] >= 0.4) &
                             (early_rules['Lift'] >= 1.2)]
print('Earlier rules passing filters:', len(discovered))
''', supporting=False)

md(r'''
### 6.6 Check later persistence and inspect results

Join the later measurements, apply the same filters, and save the rule table.

**What to look for:** A rule may look strong earlier and still fail the later check.
''')

code(r'''
rules = discovered.merge(later_rules, on=['Dept_A', 'Dept_B'], how='left',
                          suffixes=('_Earlier', '_Later'), validate='one_to_one')
rules['Persists_Later'] = ((rules['Joint_Observations_Later'] >= 200) &
                            (rules['Support_Later'] >= 0.05) &
                            (rules['Confidence_Later'] >= 0.4) & (rules['Lift_Later'] >= 1.2))
rules = rules.sort_values('Lift_Earlier', ascending=False)
save_table(rules, 'department_association_rules.csv')
display(rules.head(10).round(3))
print('Earlier-period rules:', len(rules), '| Passing the same later-period checks:',
      int(rules['Persists_Later'].sum()))
''', supporting=False)

md(r'''
**Pause and explain:** Explain support, confidence, and lift for one row. What does this proxy leave unknown about actual purchasing?
''')

md(r'''
<a id="section-7"></a>

## 7. Demand forecasting: 1 and 13 weeks ahead

**Question:** can we forecast weekly monetary sales for each store and department?

We compare a recent-sales baseline, a same-week-last-year baseline, and a small
Random Forest with and without economic/weather factors. A forest averages
several decision trees to reduce reliance on one tree. Store and department IDs
are encoded as categories, rather than treated as quantities. The forest uses
20 trees and limited depth to keep runtime and explanation manageable.

We forecast **1 week ahead** and **13 weeks ahead**. Thirteen weeks is a longer
planning horizon for this short dataset; it does not demonstrate multi-year
forecasting. Both horizons use target-date calendar information and sales,
markdown, and external information available at the **forecast origin**.
Actual future economic/weather readings are never supplied to the model.

Validation targets span 13 weeks, followed by a 13-week gap, then 13 test weeks.
The gap lets validation results become available before the earliest 13-week
test forecast. Each model trains only through the earliest forecast origin in
its scoring block and stays fixed while weekly origins advance. Actual observed
history may update as each origin arrives; this is rolling-origin evaluation,
not a single forecast of the whole block from its first week.

Choose a model using validation MAE only. Then report untouched test results.
**MAE** is the average absolute sales error. **RMSE** gives larger errors more
weight. Both are in sales-value units; lower is better. Negative net sales and
negative predictions are preserved rather than silently changing the target.
''')

md(r'''
### 7.1 Choose validation and test weeks

Validation helps select an approach. The final test measures it later. The gap lets 13-week validation outcomes become known before the first test forecast.
''')

code(r'''
validation_dates = all_dates[-39:-26]
test_dates = all_dates[-13:]
print('Validation:', validation_dates.min().date(), 'to', validation_dates.max().date())
print('Test:', test_dates.min().date(), 'to', test_dates.max().date())
''', supporting=False)

md(r'''
### 7.2 List the forecast inputs

Categorical inputs are labels. Numeric inputs contain store attributes, target-calendar information, and history. External variables are compared separately.
''')

code(r'''
EXTERNAL = ['Temperature', 'Fuel_Price', 'CPI', 'Unemployment']
CATEGORICAL = ['Store', 'Dept', 'Type', 'Holiday_Type']
CORE_NUMERIC = ['Size', 'Month', 'WeekOfYear', 'Year', 'IsHoliday',
                'Sales_At_Origin', 'Recent_4W_Mean', 'Sales_52_Weeks_Ago',
                'Recorded_Markdown_Total', 'Markdown_Record_Available']
ORIGIN_NUMERIC = ['Recorded_Markdown_Total', 'Markdown_Record_Available'] + EXTERNAL
''', supporting=False)

md(r'''
### 7.3 Prepare historical lookup tables

Rename historical dates to Origin_Date for exact joins. Move old sales dates forward 52 weeks so each target can find its year-ago value.
''')

code(r'''
origin_sales = history.rename(columns={'Date': 'Origin_Date', 'Weekly_Sales': 'Sales_At_Origin'})
origin_factors = store_weeks[['Store', 'Date'] + ORIGIN_NUMERIC].rename(
    columns={'Date': 'Origin_Date'})
year_ago = df[KEY + ['Weekly_Sales']].rename(columns={'Weekly_Sales': 'Sales_52_Weeks_Ago'})
year_ago['Date'] = year_ago['Date'] + pd.Timedelta(weeks=52)
''', supporting=False)

md(r'''
### 7.4 Define how to build a forecast input table

Origin_Date is when the prediction is made. Join sales and external context from that origin, plus the already-known year-ago value.
''')

code(r'''
def make_forecast_features(targets, horizon):
    result = targets.copy()
    result['Origin_Date'] = result['Date'] - pd.Timedelta(weeks=horizon)
    result['Month'] = result['Date'].dt.month
    result['WeekOfYear'] = result['Date'].dt.isocalendar().week.astype(int)
    result['Year'] = result['Date'].dt.year
    result = result.merge(origin_sales, on=['Store', 'Dept', 'Origin_Date'],
                            how='left', validate='many_to_one')
    result = result.merge(origin_factors, on=['Store', 'Origin_Date'],
                            how='left', validate='many_to_one')
    result = result.merge(year_ago, on=KEY, how='left', validate='many_to_one')
    assert ((result['Date'] - pd.Timedelta(weeks=52)) <= result['Origin_Date']).all()
    return result
''', supporting=False)

md(r'''
### 7.5 Define the small Random Forest

Prepare numeric values and encode categories as yes/no columns. The forest averages 20 small decision trees. This function creates a fresh model; it does not train it yet.
''')

code(r'''
def make_forest(include_external):
    numeric = CORE_NUMERIC + (EXTERNAL if include_external else [])
    preparation = ColumnTransformer([
        ('numeric', SimpleImputer(strategy='median', add_indicator=True), numeric),
        ('category', OneHotEncoder(handle_unknown='ignore'), CATEGORICAL)
    ], sparse_threshold=1.0)
    forest = RandomForestRegressor(n_estimators=20, max_depth=12, min_samples_leaf=30,
                                    max_samples=0.5, max_features=0.5,
                                    random_state=SEED, n_jobs=2)
    return Pipeline([('preparation', preparation), ('forest', forest)])
''', supporting=False)

md(r'''
### 7.6 Define two simple baselines

Recent sales repeats the origin value. Year-ago sales repeats the same week from last year. Missing history falls back to training-only averages.
''')

code(r'''
def baseline_predictions(train, target):
    # These fallbacks use only the corresponding model's training rows.
    means = train.groupby(['Store', 'Dept'])['Weekly_Sales'].mean()
    keys = pd.MultiIndex.from_frame(target[['Store', 'Dept']])
    fallback = pd.Series(means.reindex(keys).to_numpy(), index=target.index).fillna(
        train['Weekly_Sales'].median())
    recent = target['Sales_At_Origin'].fillna(target['Recent_4W_Mean']).fillna(fallback)
    seasonal = target['Sales_52_Weeks_Ago'].fillna(recent)
    return {'Recent sales': recent.to_numpy(), 'Year-ago sales': seasonal.to_numpy()}
''', supporting=False)

md(r'''
### 7.7 Define forecast error measures

MAE averages absolute mistakes. RMSE gives larger mistakes more weight. Lower values are better; both have the same units as sales.
''')

code(r'''
def score(y_true, prediction):
    return {'MAE': mean_absolute_error(y_true, prediction),
            'RMSE': float(np.sqrt(mean_squared_error(y_true, prediction)))}
''', supporting=False)

md(r'''
### 7.8 Build inputs for both horizons

Use the same feature recipe for forecasts made one and thirteen weeks ahead.

**What to look for:** For a one-week forecast, the origin is exactly seven days before the target.
''')

code(r'''
target_columns = KEY + ['Weekly_Sales', 'Size', 'Type', 'IsHoliday', 'Holiday_Type']
forecast_frames = {h: make_forecast_features(df[target_columns], h) for h in [1, 13]}

one_week_inputs = forecast_frames[1]
example = one_week_inputs.loc[(one_week_inputs['Store'] == 1) & (one_week_inputs['Dept'] == 1)]
display(example[['Date', 'Origin_Date', 'Sales_At_Origin', 'Sales_52_Weeks_Ago']].tail(3))
''', supporting=False)

md(r'''
### 7.9 Inspect the date boundaries

Each fitting cutoff is no later than the earliest origin in its scoring block. This prevents training on labels that were unavailable then.
''')

code(r'''
split_rows = []
for horizon in [1, 13]:
    for name, dates in [('Validation', validation_dates), ('Test', test_dates)]:
        cutoff = dates.min() - pd.Timedelta(weeks=horizon)
        split_rows.append({'Horizon_Weeks': horizon, 'Block': name, 'Train_Through': cutoff,
                           'Target_From': dates.min(), 'Target_Through': dates.max()})
splits = pd.DataFrame(split_rows)
assert validation_dates.max() < test_dates.min() - pd.Timedelta(weeks=13)
display(splits)
save_table(splits, 'forecast_date_splits.csv')
''', supporting=False)

md(r'''
### 7.10 Prepare containers for results

Lists collect score rows; dictionaries keep the fitted models and selected names for each horizon.
''')

code(r'''
validation_rows, test_rows, test_predictions = [], [], []
chosen_models, test_models, validation_models, validation_parts = {}, {}, {}, {}
''', supporting=False)

md(r'''
#### Walkthrough: 1-week-ahead forecasts

Follow each step below for the short-term forecast.
''')

md(r'''
### 7.11 Select 1-week validation training rows

Fit only on labels known at the earliest validation origin. Keep the later validation rows separate.
''')

code(r'''
horizon = 1
frame = forecast_frames[horizon]
val_cutoff = validation_dates.min() - pd.Timedelta(weeks=horizon)
train = frame.loc[(frame['Date'] <= val_cutoff) &
                  (frame['Origin_Date'] >= all_dates.min())].copy()
valid = frame.loc[frame['Date'].isin(validation_dates)].copy()
assert train['Date'].max() <= valid['Origin_Date'].min()
validation_parts[horizon] = valid
print('Training through:', train['Date'].max().date())
print('Validation rows:', len(valid))
''', supporting=False)

md(r'''
### 7.12 Predict validation with the two baselines

Calculate the simple reference predictions before training machine learning models.
''')

code(r'''
predictions = baseline_predictions(train, valid)
''', supporting=False)

md(r'''
### 7.13 Train and validate the forest with core inputs

Create the model, learn from training sales, and predict the separate validation rows. This step may take a minute.
''')

code(r'''
model = make_forest(include_external=False)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: core'] = model.predict(valid)
validation_models[(horizon, 'Forest: core')] = model
print(score(valid['Weekly_Sales'], predictions['Forest: core']))
''', supporting=False)

md(r'''
### 7.14 Train and validate the forest with external inputs

Create the model, learn from training sales, and predict the separate validation rows. This step may take a minute.
''')

code(r'''
model = make_forest(include_external=True)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: external'] = model.predict(valid)
validation_models[(horizon, 'Forest: external')] = model
print(score(valid['Weekly_Sales'], predictions['Forest: external']))
''', supporting=False)

md(r'''
### 7.15 Compare validation errors and lock the choice

Select the lowest validation MAE. Final test results will not be used to change this selection.
''')

code(r'''
for name, prediction in predictions.items():
    validation_rows.append({'Horizon_Weeks': horizon, 'Model': name,
                            **score(valid['Weekly_Sales'], prediction)})
chosen = min(predictions, key=lambda name: mean_absolute_error(
    valid['Weekly_Sales'], predictions[name]))
chosen_models[horizon] = chosen
current_scores = pd.DataFrame(validation_rows)
display(current_scores.loc[current_scores['Horizon_Weeks'] == horizon].round(2))
print('Selected using validation:', chosen)
''', supporting=False)

md(r'''
### 7.16 Select the final test rows and refitting history

More history is now available. Refit through the earliest test origin while preserving the choice already made.
''')

code(r'''
test_cutoff = test_dates.min() - pd.Timedelta(weeks=horizon)
train = frame.loc[(frame['Date'] <= test_cutoff) &
                  (frame['Origin_Date'] >= all_dates.min())].copy()
test = frame.loc[frame['Date'].isin(test_dates)].copy()
assert train['Date'].max() <= test['Origin_Date'].min()
assert valid['Date'].max() <= test['Origin_Date'].min()
predictions = baseline_predictions(train, test)
print('Refitting through:', train['Date'].max().date())
''', supporting=False)

md(r'''
### 7.17 Refit and test the forest with core inputs

Fit a fresh model on available history, then predict the test rows. Both forests are reported for comparison; the selected approach remains locked.
''')

code(r'''
model = make_forest(include_external=False)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: core'] = model.predict(test)
test_models[(horizon, 'Forest: core')] = model
print(score(test['Weekly_Sales'], predictions['Forest: core']))
''', supporting=False)

md(r'''
### 7.18 Refit and test the forest with external inputs

Fit a fresh model on available history, then predict the test rows. Both forests are reported for comparison; the selected approach remains locked.
''')

code(r'''
model = make_forest(include_external=True)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: external'] = model.predict(test)
test_models[(horizon, 'Forest: external')] = model
print(score(test['Weekly_Sales'], predictions['Forest: external']))
''', supporting=False)

md(r'''
### 7.19 Record test scores and row-level predictions

Keep actual values, forecast dates, and every approach’s predictions so the calculations can be checked.
''')

code(r'''
for name, prediction in predictions.items():
    test_rows.append({'Horizon_Weeks': horizon, 'Model': name,
                      'Selected_On_Validation': name == chosen,
                      **score(test['Weekly_Sales'], prediction)})
result = test[KEY + ['Origin_Date', 'Weekly_Sales', 'IsHoliday']].copy()
result['Horizon_Weeks'] = horizon
result['Selected_Model'] = chosen
result['Prediction'] = predictions[chosen]
for name, values in predictions.items():
    result[name] = values
test_predictions.append(result)
display(result[KEY + ['Weekly_Sales', 'Prediction']].head())
''', supporting=False)

md(r'''
#### Walkthrough: 13-week-ahead forecasts

Repeat the same steps with an earlier origin. Only the horizon changes; the evaluation rules stay the same.
''')

md(r'''
### 7.20 Select 13-week validation training rows

Fit only on labels known at the earliest validation origin. Keep the later validation rows separate.
''')

code(r'''
horizon = 13
frame = forecast_frames[horizon]
val_cutoff = validation_dates.min() - pd.Timedelta(weeks=horizon)
train = frame.loc[(frame['Date'] <= val_cutoff) &
                  (frame['Origin_Date'] >= all_dates.min())].copy()
valid = frame.loc[frame['Date'].isin(validation_dates)].copy()
assert train['Date'].max() <= valid['Origin_Date'].min()
validation_parts[horizon] = valid
print('Training through:', train['Date'].max().date())
print('Validation rows:', len(valid))
''', supporting=False)

md(r'''
### 7.21 Predict validation with the two baselines

Calculate the simple reference predictions before training machine learning models.
''')

code(r'''
predictions = baseline_predictions(train, valid)
''', supporting=False)

md(r'''
### 7.22 Train and validate the forest with core inputs

Create the model, learn from training sales, and predict the separate validation rows. This step may take a minute.
''')

code(r'''
model = make_forest(include_external=False)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: core'] = model.predict(valid)
validation_models[(horizon, 'Forest: core')] = model
print(score(valid['Weekly_Sales'], predictions['Forest: core']))
''', supporting=False)

md(r'''
### 7.23 Train and validate the forest with external inputs

Create the model, learn from training sales, and predict the separate validation rows. This step may take a minute.
''')

code(r'''
model = make_forest(include_external=True)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: external'] = model.predict(valid)
validation_models[(horizon, 'Forest: external')] = model
print(score(valid['Weekly_Sales'], predictions['Forest: external']))
''', supporting=False)

md(r'''
### 7.24 Compare validation errors and lock the choice

Select the lowest validation MAE. Final test results will not be used to change this selection.
''')

code(r'''
for name, prediction in predictions.items():
    validation_rows.append({'Horizon_Weeks': horizon, 'Model': name,
                            **score(valid['Weekly_Sales'], prediction)})
chosen = min(predictions, key=lambda name: mean_absolute_error(
    valid['Weekly_Sales'], predictions[name]))
chosen_models[horizon] = chosen
current_scores = pd.DataFrame(validation_rows)
display(current_scores.loc[current_scores['Horizon_Weeks'] == horizon].round(2))
print('Selected using validation:', chosen)
''', supporting=False)

md(r'''
### 7.25 Select the final test rows and refitting history

More history is now available. Refit through the earliest test origin while preserving the choice already made.
''')

code(r'''
test_cutoff = test_dates.min() - pd.Timedelta(weeks=horizon)
train = frame.loc[(frame['Date'] <= test_cutoff) &
                  (frame['Origin_Date'] >= all_dates.min())].copy()
test = frame.loc[frame['Date'].isin(test_dates)].copy()
assert train['Date'].max() <= test['Origin_Date'].min()
assert valid['Date'].max() <= test['Origin_Date'].min()
predictions = baseline_predictions(train, test)
print('Refitting through:', train['Date'].max().date())
''', supporting=False)

md(r'''
### 7.26 Refit and test the forest with core inputs

Fit a fresh model on available history, then predict the test rows. Both forests are reported for comparison; the selected approach remains locked.
''')

code(r'''
model = make_forest(include_external=False)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: core'] = model.predict(test)
test_models[(horizon, 'Forest: core')] = model
print(score(test['Weekly_Sales'], predictions['Forest: core']))
''', supporting=False)

md(r'''
### 7.27 Refit and test the forest with external inputs

Fit a fresh model on available history, then predict the test rows. Both forests are reported for comparison; the selected approach remains locked.
''')

code(r'''
model = make_forest(include_external=True)
model.fit(train, train['Weekly_Sales'])
predictions['Forest: external'] = model.predict(test)
test_models[(horizon, 'Forest: external')] = model
print(score(test['Weekly_Sales'], predictions['Forest: external']))
''', supporting=False)

md(r'''
### 7.28 Record test scores and row-level predictions

Keep actual values, forecast dates, and every approach’s predictions so the calculations can be checked.
''')

code(r'''
for name, prediction in predictions.items():
    test_rows.append({'Horizon_Weeks': horizon, 'Model': name,
                      'Selected_On_Validation': name == chosen,
                      **score(test['Weekly_Sales'], prediction)})
result = test[KEY + ['Origin_Date', 'Weekly_Sales', 'IsHoliday']].copy()
result['Horizon_Weeks'] = horizon
result['Selected_Model'] = chosen
result['Prediction'] = predictions[chosen]
for name, values in predictions.items():
    result[name] = values
test_predictions.append(result)
display(result[KEY + ['Weekly_Sales', 'Prediction']].head())
''', supporting=False)

md(r'''
### 7.29 Combine and save both horizons

Combine the score tables and prediction rows after completing both walkthroughs.
''')

code(r'''
validation_scores = pd.DataFrame(validation_rows)
test_scores = pd.DataFrame(test_rows)
test_predictions = pd.concat(test_predictions, ignore_index=True)
display(validation_scores.round(2), test_scores.round(2))
save_table(validation_scores, 'forecast_validation_metrics.csv')
save_table(test_scores, 'forecast_test_metrics.csv')
save_table(test_predictions, 'forecast_test_predictions.csv')
''', supporting=False)

md(r'''
### 7.30 Inspect errors by department and holiday status

Chain totals can hide local mistakes. Break errors down by store-department and holiday status.
''')

code(r'''
test_predictions['Absolute_Error'] = (test_predictions['Weekly_Sales'] -
                                     test_predictions['Prediction']).abs()
error_by_series = test_predictions.groupby(['Horizon_Weeks', 'Store', 'Dept'], as_index=False).agg(
    MAE=('Absolute_Error', 'mean'), Observed_Weeks=('Date', 'size'))
error_by_holiday = test_predictions.groupby(['Horizon_Weeks', 'IsHoliday'], as_index=False).agg(
    MAE=('Absolute_Error', 'mean'), Observations=('Date', 'size'))
save_table(error_by_series, 'forecast_error_by_store_department.csv')
save_table(error_by_holiday, 'forecast_error_by_holiday.csv')
display(error_by_holiday.round(2))
''', supporting=False)

md(r'''
### 7.31 Plot final test predictions against actual sales

Compare actual and selected predictions at the chain level for each horizon.
''')

code(r'''
fig, axes = plt.subplots(1, 2, figsize=(13, 4))
for ax, horizon in zip(axes, [1, 13]):
    summary = test_predictions.loc[test_predictions['Horizon_Weeks'].eq(horizon)].groupby(
        'Date')[['Weekly_Sales', 'Prediction']].sum() / 1e6
    ax.plot(summary.index, summary['Weekly_Sales'], label='Actual', marker='o')
    ax.plot(summary.index, summary['Prediction'], label='Selected forecast', marker='s')
    ax.set(title=f'{horizon}-week-ahead forecasts: final test period',
           xlabel='Target week', ylabel='Chain weekly sales (millions)')
    ax.tick_params(axis='x', rotation=35)
    ax.legend()
save_chart('06_forecast_vs_actual.png')
''', supporting=False)

md(r'''
**Pause and explain:** Using one row, identify the origin and target dates. Which approach did validation select, and what does its test MAE mean?
''')

md(r'''
<a id="section-8"></a>

## 8. External factor impact

**Question:** do CPI, unemployment, fuel price, and temperature add predictive value?

We compare otherwise identical forests with and without these four variables.
The values are taken at the forecast origin, not from the future target week.
The test comparison reports what happened; model selection remains based on
validation. Negative improvement means external inputs made predictions worse.

For a second view, we shuffle each external variable on a fixed validation
sample and measure the MAE change. This tests the model's reliance on a variable,
not a causal effect. Correlated variables may substitute for each other.
Store-demeaned correlations reduce differences in store scale, but do not
remove seasonality, time trends, or other confounding factors.
''')

md(r'''
### 8.1 Compare forecasts with and without external inputs

Compare otherwise matched forests. A negative improvement means the added inputs made test MAE worse.
''')

code(r'''
external_comparison = test_scores.loc[test_scores['Model'].str.startswith('Forest')].pivot(
    index='Horizon_Weeks', columns='Model', values='MAE').reset_index()
external_comparison['MAE_Improvement_Percent'] = 100 * (
    external_comparison['Forest: core'] - external_comparison['Forest: external']) / external_comparison['Forest: core']
save_table(external_comparison, 'external_factor_model_comparison.csv')
display(external_comparison.round(3))
''', supporting=False)

md(r'''
### 8.2 Set up a small validation sensitivity check

Take a repeatable sample of validation rows and measure the external-input model’s original MAE.
''')

code(r'''
sample = validation_parts[1].sample(n=min(3000, len(validation_parts[1])), random_state=SEED)
impact_model = validation_models[(1, 'Forest: external')]
base_mae = mean_absolute_error(sample['Weekly_Sales'], impact_model.predict(sample))
rng = np.random.default_rng(SEED)
impact_rows = []
''', supporting=False)

md(r'''
### 8.3 Shuffle one external variable at a time

Mix up a variable’s values and predict again. A larger MAE increase suggests the model relied on that variable. Repeat three times to show variability.
''')

code(r'''
for factor in EXTERNAL:
    changes = []
    for repeat in range(3):
        shuffled = sample.copy()
        shuffled[factor] = rng.permutation(shuffled[factor].to_numpy())
        changes.append(mean_absolute_error(sample['Weekly_Sales'],
                                           impact_model.predict(shuffled)) - base_mae)
    impact_rows.append({'Factor': factor, 'MAE_Increase_When_Shuffled': np.mean(changes),
                        'Repeat_Std': np.std(changes)})
external_impact = pd.DataFrame(impact_rows).sort_values(
    'MAE_Increase_When_Shuffled', ascending=False)
save_table(external_impact, 'external_factor_validation_importance.csv')
display(external_impact.round(3))
''', supporting=False)

md(r'''
### 8.4 Inspect within-store correlations

Subtract store averages before calculating correlations so differences in store scale have less influence. Time and seasonality can still confound the relationship.
''')

code(r'''
demeaned = store_weeks[['Weekly_Sales'] + EXTERNAL] - store_weeks.groupby('Store')[
    ['Weekly_Sales'] + EXTERNAL].transform('mean')
correlations = demeaned.corr()['Weekly_Sales'].drop('Weekly_Sales').rename(
    'Within_Store_Correlation').rename_axis('Factor').reset_index()
save_table(correlations, 'external_factor_correlations.csv')
display(correlations.round(3))
''', supporting=False)

md(r'''
### 8.5 Plot external-input sensitivity

Read the chart as predictive reliance, not a causal economic effect.
''')

code(r'''
fig, ax = plt.subplots()
ax.barh(external_impact['Factor'], external_impact['MAE_Increase_When_Shuffled'])
ax.axvline(0, color='black', linewidth=1)
ax.set(title='External inputs: one-week model validation sensitivity',
        xlabel='MAE increase after shuffling (sales-value units)')
save_chart('07_external_factor_importance.png')
''', supporting=False)

md(r'''
**Pause and explain:** Did external inputs improve the test forecasts? Why is predictive reliance different from causation?
''')

md(r'''
<a id="section-9"></a>

## 9. Future forecasts and saved models

After evaluation, we refit the validation-selected approach on all available
sales history and predict the weeks 1 and 13 weeks after the final sales date.
These are two target weeks, not a prediction for every intervening week.
We also build a separate, simple 52-week seasonal planning projection below.
Future holiday flags are scheduled calendar information from the supplied
feature file. Other future feature values are not used.

We include every historically observed store-department pair. Some may no longer
be active: `Weeks_Since_Last_Observation` and `Observed_At_Origin` make that
uncertainty visible. The fallback handles missing origin observations but does
not establish that an inactive department will reopen. Confirm active ranges
before operational use. Future forecasts have no known actual values or scores.
''')

md(r'''
### 9.1 List known store-department pairs

Record when each pair was last observed. Some historical pairs may no longer be active.
''')

code(r'''
future_results, model_manifest = [], []
last_observed = df.groupby(['Store', 'Dept'])['Date'].max().rename('Last_Observed_Date').reset_index()
known_pairs = df[['Store', 'Dept', 'Type', 'Size']].drop_duplicates(['Store', 'Dept'])
''', supporting=False)

md(r'''
### 9.2 Build the future target 1 week(s) ahead

Create the target date and attach its scheduled holiday flag. Future measured economic or weather values are not used.
''')

code(r'''
horizon = 1
target_date = all_dates.max() + pd.Timedelta(weeks=horizon)
targets = known_pairs.copy()
targets['Date'] = target_date
schedule = features.loc[features['Date'].eq(target_date), ['Store', 'IsHoliday']]
targets = targets.merge(schedule, on='Store', how='left', validate='many_to_one')
assert targets['IsHoliday'].notna().all(), 'Supply a verified future holiday calendar.'
targets['Holiday_Type'] = np.where(targets['IsHoliday'], targets['Date'].dt.month.map(
    {2: 'Super Bowl', 9: 'Labor Day', 11: 'Thanksgiving', 12: 'Year-end holiday'}), 'Regular week')
''', supporting=False)

md(r'''
### 9.3 Build available inputs and choose the locked approach

Use the same history recipe and validation-selected name used during evaluation.
''')

code(r'''
future = make_forecast_features(targets, horizon)
train = forecast_frames[horizon].loc[
    forecast_frames[horizon]['Origin_Date'].ge(all_dates.min())].copy()
name = chosen_models[horizon]
fitted_model = None
''', supporting=False)

md(r'''
### 9.4 Refit on all observed history and predict

If the selected approach is a forest, fit it on all available history. Otherwise use the selected baseline.
''')

code(r'''
if name.startswith('Forest'):
    print(f'Refit final {horizon}-week model: {name}', flush=True)
    fitted_model = make_forest(name == 'Forest: external')
    fitted_model.fit(train, train['Weekly_Sales'])
    prediction = fitted_model.predict(future)
else:
    prediction = baseline_predictions(train, future)[name]
''', supporting=False)

md(r'''
### 9.5 Add forecast coverage and recency flags

Preserve the origin, target, and time since last observation so stale histories remain visible.
''')

code(r'''
result = future[KEY + ['Origin_Date']].copy()
result['Horizon_Weeks'] = horizon
result['Prediction'] = prediction
result['Selected_Model'] = name
result['Observed_At_Origin'] = future['Sales_At_Origin'].notna()
result = result.merge(last_observed, on=['Store', 'Dept'], validate='one_to_one')
result['Weeks_Since_Last_Observation'] = (
    (result['Origin_Date'] - result['Last_Observed_Date']).dt.days // 7)
future_results.append(result)
display(result.head())
''', supporting=False)

md(r'''
### 9.6 Save the forecast artifact

Store the selected approach and input definitions for reproducibility.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
filename = f'forecast_{horizon}_week.joblib'
joblib.dump({'model': fitted_model, 'selected_approach': name,
             'horizon_weeks': horizon, 'trained_through': all_dates.max(),
             'training_pair_means': train.groupby(['Store', 'Dept'])['Weekly_Sales'].mean(),
             'training_global_median': train['Weekly_Sales'].median(),
             'numeric_features': CORE_NUMERIC + (EXTERNAL if name == 'Forest: external' else []),
             'categorical_features': CATEGORICAL, 'versions': versions},
            MODELS / filename, compress=3)
model_manifest.append({'Horizon_Weeks': horizon, 'Selected_Approach': name,
                       'Train_Through': str(all_dates.max().date()),
                       'Future_Target': str(target_date.date()), 'Artifact': filename})
''', supporting=True)

md(r'''
### 9.7 Build the future target 13 week(s) ahead

Create the target date and attach its scheduled holiday flag. Future measured economic or weather values are not used.
''')

code(r'''
horizon = 13
target_date = all_dates.max() + pd.Timedelta(weeks=horizon)
targets = known_pairs.copy()
targets['Date'] = target_date
schedule = features.loc[features['Date'].eq(target_date), ['Store', 'IsHoliday']]
targets = targets.merge(schedule, on='Store', how='left', validate='many_to_one')
assert targets['IsHoliday'].notna().all(), 'Supply a verified future holiday calendar.'
targets['Holiday_Type'] = np.where(targets['IsHoliday'], targets['Date'].dt.month.map(
    {2: 'Super Bowl', 9: 'Labor Day', 11: 'Thanksgiving', 12: 'Year-end holiday'}), 'Regular week')
''', supporting=False)

md(r'''
### 9.8 Build available inputs and choose the locked approach

Use the same history recipe and validation-selected name used during evaluation.
''')

code(r'''
future = make_forecast_features(targets, horizon)
train = forecast_frames[horizon].loc[
    forecast_frames[horizon]['Origin_Date'].ge(all_dates.min())].copy()
name = chosen_models[horizon]
fitted_model = None
''', supporting=False)

md(r'''
### 9.9 Refit on all observed history and predict

If the selected approach is a forest, fit it on all available history. Otherwise use the selected baseline.
''')

code(r'''
if name.startswith('Forest'):
    print(f'Refit final {horizon}-week model: {name}', flush=True)
    fitted_model = make_forest(name == 'Forest: external')
    fitted_model.fit(train, train['Weekly_Sales'])
    prediction = fitted_model.predict(future)
else:
    prediction = baseline_predictions(train, future)[name]
''', supporting=False)

md(r'''
### 9.10 Add forecast coverage and recency flags

Preserve the origin, target, and time since last observation so stale histories remain visible.
''')

code(r'''
result = future[KEY + ['Origin_Date']].copy()
result['Horizon_Weeks'] = horizon
result['Prediction'] = prediction
result['Selected_Model'] = name
result['Observed_At_Origin'] = future['Sales_At_Origin'].notna()
result = result.merge(last_observed, on=['Store', 'Dept'], validate='one_to_one')
result['Weeks_Since_Last_Observation'] = (
    (result['Origin_Date'] - result['Last_Observed_Date']).dt.days // 7)
future_results.append(result)
display(result.head())
''', supporting=False)

md(r'''
### 9.11 Save the forecast artifact

Store the selected approach and input definitions for reproducibility.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
filename = f'forecast_{horizon}_week.joblib'
joblib.dump({'model': fitted_model, 'selected_approach': name,
             'horizon_weeks': horizon, 'trained_through': all_dates.max(),
             'training_pair_means': train.groupby(['Store', 'Dept'])['Weekly_Sales'].mean(),
             'training_global_median': train['Weekly_Sales'].median(),
             'numeric_features': CORE_NUMERIC + (EXTERNAL if name == 'Forest: external' else []),
             'categorical_features': CATEGORICAL, 'versions': versions},
            MODELS / filename, compress=3)
model_manifest.append({'Horizon_Weeks': horizon, 'Selected_Approach': name,
                       'Train_Through': str(all_dates.max().date()),
                       'Future_Target': str(target_date.date()), 'Artifact': filename})
''', supporting=True)

md(r'''
### 9.12 Save the two future prediction tables together

Keep the one-week and thirteen-week predictions in one output table.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
future_results = pd.concat(future_results, ignore_index=True)
save_table(future_results, 'future_sales_forecasts.csv')
(MODELS / 'manifest.json').write_text(json.dumps(
    {'environment': versions, 'forecast_models': model_manifest}, indent=2), encoding='utf-8')
display(future_results.head())
''', supporting=True)

md(r'''
### Annual planning: a simple 52-week seasonal projection

To cover long-term planning explicitly, we repeat last year's same-week sales
for each of the next 52 weeks. This is a seasonal baseline, not a complex annual
machine learning model. Missing year-ago values fall back to origin-week sales,
then the recent average, then training-only pair/global averages.

We check the predefined approach using one historical origin, 52 weeks before
the end of sales history. We compare recent-sales and year-ago baselines on
observed later rows for pairs already known at that origin. The approach is
fixed in advance; this check does not choose it using future outcomes. This
period overlaps other experiments and is not an additional independent test.
One annual backtest cannot establish stable long-term accuracy.

No future economic measurements or holiday readings are needed for this simple
projection. Forecasts include observation-recency flags and are planning
scenarios to review, rather than exact stock orders or promised growth.
''')

md(r'''
### 9.13 Define the annual seasonal planning rule

Repeat the matching week from last year, using only observations known at one fixed origin. The fallbacks are the same as the baselines above.
''')

code(r'''
def annual_plan(targets, origin):
    plan = targets.copy()
    plan['Origin_Date'] = origin
    plan = plan.merge(origin_sales, on=['Store', 'Dept', 'Origin_Date'],
                       how='left', validate='many_to_one')
    plan = plan.merge(year_ago, on=KEY, how='left', validate='many_to_one')
    assert (plan['Date'] - pd.Timedelta(weeks=52)).le(origin).all()
    available = df.loc[df['Date'].le(origin)]
    prediction = baseline_predictions(available, plan)
    plan['Recent_Baseline'] = prediction['Recent sales']
    plan['Prediction'] = prediction['Year-ago sales']
    return plan
''', supporting=False)

md(r'''
### 9.14 Choose an origin for the annual historical check

Use an origin 52 weeks before the final sales week. Evaluate pairs that were already known at that origin.
''')

code(r'''
annual_origin = all_dates[-53]
known_then = df.loc[df['Date'].le(annual_origin), ['Store', 'Dept']].drop_duplicates()
annual_targets = df.loc[df['Date'].gt(annual_origin), KEY + ['Weekly_Sales']].merge(
    known_then, on=['Store', 'Dept'], how='inner', validate='many_to_one')
''', supporting=False)

md(r'''
### 9.15 Measure the annual baseline errors

Compare fixed-origin recent and year-ago predictions over the following 52 weeks. This is one overlapping historical check, not an extra independent test.
''')

code(r'''
annual_backtest = annual_plan(annual_targets, annual_origin)
annual_metrics = pd.DataFrame([
    {'Approach': 'Fixed-origin recent sales', **score(annual_backtest['Weekly_Sales'], annual_backtest['Recent_Baseline'])},
    {'Approach': 'Fixed-origin year-ago sales', **score(annual_backtest['Weekly_Sales'], annual_backtest['Prediction'])}])
annual_coverage = len(annual_backtest) / df['Date'].gt(annual_origin).sum()
save_table(annual_metrics, 'annual_planning_backtest_metrics.csv')
save_table(annual_backtest[KEY + ['Origin_Date', 'Weekly_Sales', 'Prediction', 'Recent_Baseline']],
           'annual_planning_backtest_predictions.csv')
display(annual_metrics.round(2))
print('Annual backtest origin:', annual_origin.date(), '| observed-row coverage:', f'{annual_coverage:.2%}')
''', supporting=False)

md(r'''
### 9.16 Create the next 52 weekly planning dates

Create a full-year grid of known pairs and future weeks, then apply the predefined seasonal rule.
''')

code(r'''
future_weeks = pd.DataFrame({'Date': pd.date_range(all_dates.max() + pd.Timedelta(weeks=1), periods=52, freq='W-FRI')})
annual_future = annual_plan(known_pairs[['Store', 'Dept']].merge(future_weeks, how='cross'), all_dates.max())
print('Planning weeks:', annual_future['Date'].nunique())
''', supporting=False)

md(r'''
### 9.17 Flag stale histories and save the annual plan

Add recency indicators before saving the future projection. Future actual sales are unavailable.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
annual_future = annual_future.merge(last_observed, on=['Store', 'Dept'], validate='many_to_one')
annual_future['Observed_At_Origin'] = annual_future['Sales_At_Origin'].notna()
annual_future['Weeks_Since_Last_Observation'] = (
    (annual_future['Origin_Date'] - annual_future['Last_Observed_Date']).dt.days // 7)
save_table(annual_future[KEY + ['Origin_Date', 'Prediction', 'Observed_At_Origin',
                               'Weeks_Since_Last_Observation']], 'annual_52_week_sales_plan.csv')
''', supporting=True)

md(r'''
### 9.18 Save the annual baseline definition

Save the fallback averages and update the artifact list.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
joblib.dump({'approach': 'Predefined year-ago planning baseline',
             'origin': all_dates.max(), 'horizon_weeks': 52,
             'fallback_pair_means': df.groupby(['Store', 'Dept'])['Weekly_Sales'].mean(),
             'fallback_global_median': df['Weekly_Sales'].median()},
            MODELS / 'annual_planning_baseline.joblib', compress=3)
model_manifest.append({'Horizon_Weeks': 52, 'Selected_Approach': 'Predefined seasonal planning baseline',
                       'Train_Through': str(all_dates.max().date()),
                       'Future_Target': 'Each of the next 52 weeks', 'Artifact': 'annual_planning_baseline.joblib'})
(MODELS / 'manifest.json').write_text(json.dumps(
    {'environment': versions, 'forecast_models': model_manifest}, indent=2), encoding='utf-8')
''', supporting=True)

md(r'''
### 9.19 Plot the historical annual planning check

Compare the year-ago projection with observed totals for previously known pairs.
''')

code(r'''
annual_totals = annual_backtest.groupby('Date')[['Weekly_Sales', 'Prediction']].sum() / 1e6
fig, ax = plt.subplots()
ax.plot(annual_totals.index, annual_totals['Weekly_Sales'], label='Actual')
ax.plot(annual_totals.index, annual_totals['Prediction'], label='Year-ago baseline')
ax.set(title='One 52-week planning backtest: pairs known at the origin',
        xlabel='Target week', ylabel='Weekly sales (millions)')
ax.legend()
save_chart('08_annual_planning_backtest.png')
''', supporting=False)

md(r'''
**Pause and explain:** How does a one-origin annual projection differ from forecasts made at advancing weekly origins? Which future histories need review?
''')

md(r'''
<a id="section-10"></a>

## 10. Business actions, implementation challenges, and final report

**Question:** how should the business act on the findings?

The following steps create one strategy per observed store segment, plus department
association pilots and anomaly-review actions. Recommendations use relative
segment profiles and observed forecast errors. Before ordering stock, the
business needs unit sales, prices, lead times, service-level targets, and stock
availability. Sales-value forecasts alone cannot determine reorder quantities.

The report includes the measured results, methods, limitations, and pilot
success measures. Financial benefits must be measured after implementation.
''')

md(r'''
### 10.1 Define the segment comparison levels

Use median store profiles to distinguish relatively high volume, variability, and recorded markdown amounts.
''')

code(r'''
median_volume = profiles['Avg_Weekly_Sales'].median()
median_variability = profiles['Sales_Variability'].median()
median_markdown = profiles['Avg_Recorded_Markdown'].median()
strategies = segment_summary[['Segment', 'Stores']].copy()
''', supporting=False)

md(r'''
### 10.2 Suggest inventory actions

Use segment volume for replenishment priority and variability for review frequency.
''')

code(r'''
high_volume = segment_summary['Avg_Weekly_Sales'] >= median_volume
high_variability = segment_summary['Sales_Variability'] >= median_variability
strategies['Inventory_Action'] = np.where(high_volume,
    'Prioritize availability checks for high-volume departments.',
    'Use smaller replenishment trials and monitor excess stock.')
strategies['Inventory_Action'] += np.where(high_variability,
    ' Review forecasts and buffers weekly because sales are relatively variable.',
    ' Use a regular replenishment review cycle and monitor exceptions.')
display(strategies[['Segment', 'Inventory_Action']])
''', supporting=False)

md(r'''
### 10.3 Suggest segment marketing pilots

Use descriptive holiday patterns and recorded markdown levels to propose controlled trials. These proposals are not proven returns.
''')

code(r'''
holiday_sensitive = segment_summary['Holiday_Ratio'] > 1
high_markdown = segment_summary['Avg_Recorded_Markdown'] >= median_markdown
strategies['Marketing_Action'] = np.where(holiday_sensitive,
    'Pilot store-segment offers around scheduled holiday peaks.',
    'Pilot targeted offers in ordinary trading weeks and measure incremental response.')
strategies['Marketing_Action'] += ' Compare similar stores with and without the offer; recorded markdowns do not establish ROI.'
strategies['Marketing_Action'] += np.where(high_markdown,
    ' Review larger recorded markdown amounts and pilot a lower-cost targeted offer.',
    ' Trial a small targeted markdown and measure margin against a control group.')
display(strategies[['Segment', 'Marketing_Action']])
''', supporting=False)

md(r'''
### 10.4 Add measures of success and implementation needs

Document what to measure in a pilot and what extra data is needed before ordering stock.
''')

code(r'''
strategies['Markdown_Context'] = segment_summary['Avg_Recorded_Markdown'].map(
    lambda amount: f'Mean recorded markdown: {amount:,.2f}')
strategies['Pilot_Measures'] = 'Stockout rate, excess stock, forecast MAE, incremental margin'
strategies['Implementation_Challenge'] = 'Requires unit demand, stock, price, margin, and lead-time data'
save_table(strategies, 'segment_business_strategies.csv')
display(strategies)
''', supporting=False)

md(r'''
### 10.5 Prioritize store-department forecast reviews

Attach segment names to the error table and list larger forecasting errors first.
''')

code(r'''
inventory_priorities = error_by_series.merge(profiles[['Store', 'Segment']],
                                              on='Store', validate='many_to_one')
inventory_priorities = inventory_priorities.sort_values(['Horizon_Weeks', 'MAE'], ascending=[True, False])
save_table(inventory_priorities, 'inventory_review_priorities.csv')
display(inventory_priorities.head())
''', supporting=False)

md(r'''
### 10.6 Prioritize store-performance investigations

Compare sales per recorded size unit with each segment’s average. Low relative values suggest investigation, not a confirmed cause.
''')

code(r'''
store_priorities = profiles[['Store', 'Segment', 'Type', 'Sales_Per_Size_Unit']].copy()
store_priorities['Relative_To_Segment_Mean'] = store_priorities['Sales_Per_Size_Unit'] / store_priorities.groupby(
    'Segment')['Sales_Per_Size_Unit'].transform('mean')
store_priorities = store_priorities.sort_values('Relative_To_Segment_Mean')
store_priorities['Review_Action'] = 'Review availability, assortment, and local constraints against segment peers'
save_table(store_priorities, 'store_optimization_priorities.csv')
display(store_priorities.head())
''', supporting=False)

md(r'''
### 10.7 Propose department association pilots

Use rules that passed the later-period check. Actual product mappings and a control group are required before testing a paired offer.
''')

code(r'''
stable_rules = rules.loc[rules['Persists_Later']].head(5)
cross_sell_pilots = stable_rules[['Dept_A', 'Dept_B', 'Support_Earlier', 'Confidence_Earlier',
                                 'Lift_Earlier', 'Support_Later', 'Confidence_Later', 'Lift_Later']].copy()
cross_sell_pilots['Proposed_Action'] = 'Identify actual products in these departments; test a paired offer with a control group'
cross_sell_pilots['Success_Measure'] = 'Incremental units and margin, after markdown cost'
save_table(cross_sell_pilots, 'cross_sell_pilots.csv')
display(cross_sell_pilots)
''', supporting=False)

md(r'''
### 10.8 Generate the final report

The report helper reads the saved results and arranges them into a document. It performs no new modeling; the analysis is visible above.

*Supporting step: saves or formats work already calculated above.*
''')

code(r'''
import sys
sys.path.insert(0, str(ROOT / 'scripts'))
from write_report import write_report

report_path = write_report(ROOT)
display(Markdown('**Report saved:** `reports/Project_Report.md`'))
''', supporting=True)

md(r'''
### 10.9 Review the selected forecasts

Finish by checking the validation-selected approaches and their final test errors.
''')

code(r'''
selected_scores = test_scores.loc[test_scores['Selected_On_Validation'],
    ['Horizon_Weeks', 'Model', 'MAE', 'RMSE']]
display(selected_scores.round(2))
print('Evidence tables:', len(list(TABLES.glob('*.csv'))))
print('Charts:', len(list(FIGURES.glob('*.png'))))
''', supporting=False)

md(r'''
**Pause and explain:** Link one recommendation to a measured result. What would you measure in a real pilot?
''')

md(r'''
## Completion and explanation check

You should now be able to explain:

1. What one row represents, what the target is, and what the data cannot tell us.
2. Why missing markdowns and negative net sales need careful handling.
3. How trends, seasons, and holidays differ from unexplained anomalies.
4. Why store profiles are scaled, how K-means works, and how groups are evaluated.
5. What support, confidence, and lift mean for our department association proxy.
6. How forecast dates and origin dates keep future information out of training.
7. Which method validation selected, its final test MAE/RMSE, and the horizon limits.
8. Whether external factors helped, without claiming causation.
9. Which business actions the findings support, and how you would test them.

The checklist maps every requirement to a notebook section and evidence file.
Measured performance and data limitations should be discussed honestly; completing
the analysis does not guarantee a particular evaluation score.
''')

notebook = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'codemirror_mode': {'name': 'ipython', 'version': 3}, 'file_extension': '.py', 'mimetype': 'text/x-python', 'name': 'python', 'nbconvert_exporter': 'python', 'pygments_lexer': 'ipython3', 'version': '3.12.10'}})
destination = ROOT / 'notebooks' / 'Retail_Analytics_Guided.ipynb'
notebook.metadata['kernelspec'] = {
    'display_name': 'Retail Analytics (.venv, Python 3.12)',
    'language': 'python', 'name': 'retail-analytics'}
nbf.write(notebook, destination)
print(f'Created {len(cells)} cells')
