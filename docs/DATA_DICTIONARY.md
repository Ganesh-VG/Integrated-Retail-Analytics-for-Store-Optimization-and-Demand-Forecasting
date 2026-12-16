# Data dictionary and assumptions

## Raw files

| File | One row represents | Key | Observed size |
|---|---|---|---|
| `sales data-set.csv` | One department in one store for one week | Store, Dept, Date | 421,570 rows |
| `Features data set.csv` | One store for one week | Store, Date | 8,190 rows |
| `stores data-set.csv` | One store | Store | 45 rows |

Sales cover 2010-02-05 through 2012-10-26: 143 weekly dates, 45 stores, 81 department IDs, and 3,331 observed store-department pairs. Not every pair appears every week. Feature dates extend through 2013-07-26. Parse dates with `%d/%m/%Y`.

## Raw fields

| Field | Meaning/use | Interpretation rule |
|---|---|---|
| Store | Store identifier | Category; not a numerical measure of store quality |
| Dept | Department identifier | Category; no product/category names supplied |
| Date | Weekly reporting date | Friday dates in the supplied sales history |
| Weekly_Sales | Weekly monetary sales for one store-department | Forecast target; negative values may be adjustments/returns, but causes are unverified |
| IsHoliday | Provided holiday-week flag | Checked between files; scheduled calendar input |
| Type | Store category A/B/C | Store attribute; category definitions not supplied |
| Size | Recorded store size | Positive numerical attribute; physical unit is not established by these files |
| Temperature | Store-week temperature measure | Weather proxy; units not established in the supplied brief/CSV |
| Fuel_Price | Store-week fuel price measure | External indicator; units not established here |
| CPI | Consumer price index | Economic indicator; observational association is not a causal effect |
| Unemployment | Unemployment measure | Economic indicator; units/region definitions need source confirmation |
| MarkDown1–5 | Five anonymized markdown measures | No product/channel definitions; missing is not proof of no promotion; negative values are not automatically errors |

## Engineered fields

| Field | Construction | Purpose/availability |
|---|---|---|
| MarkDown*_Missing | 1 if that markdown field was missing | Preserve uncertainty before zero placeholder filling |
| Markdown_Record_Available | At least one of the five fields is recorded | Distinguishes entirely missing records; not a promotion-effect indicator |
| Recorded_Markdown_Total | Sum of recorded markdown fields; missing components use zero | Partial recorded amount; not known total spend or promotion ROI |
| Negative_Sales | Weekly_Sales < 0 | Review flag; original values retained |
| Year, Month, WeekOfYear | Calendar parts of target date | Scheduled/known forecast inputs |
| Holiday_Type | Provided holiday flag plus month | Super Bowl, Labor Day, Thanksgiving, year-end holiday, regular week |
| Origin_Date | Target Date minus forecast horizon | Latest point at which input information may be used |
| Sales_At_Origin | Sales at exactly Origin_Date for that pair | Uses calendar join; gaps remain missing |
| Recent_4W_Mean | Mean sales over four calendar weeks ending at origin | Ignores unobserved values; never fills them as zero |
| Sales_52_Weeks_Ago | Exact 52-week lag from target date | Available before both supported forecast origins |
| Sales_Per_Size_Unit | Total store-week sales divided by recorded store size | Descriptive store efficiency; not a forecasting predictor derived from target sales |
| Sales_Variability | Standard deviation / mean of store-week total sales | Store-profile feature |
| Holiday_Ratio | Mean store sales in holiday weeks / ordinary weeks | Descriptive ratio; confounded by seasonality and time |
| Relative_Sales | Difference from reference pair median / robust scale | Compares unusual behavior across differently sized departments |
| Anomaly_Score | Negative Isolation Forest normality score | Larger is more unusual; not probability of an error |
| Surge | Positive sales above earlier pair-specific 75th percentile | Department-association proxy; unknown threshold stays missing |
| Observed_At_Origin | A sales record exists for the exact origin week | Forecast coverage/recency indicator |
| Weeks_Since_Last_Observation | Weeks from last pair record to forecast origin | Helps identify potentially inactive series |

## Missing values and aggregation

The sales file has no missing core fields. In matched sales history, economic/weather variables are complete; markdowns have substantial missingness. The feature file's later weeks have additional economic missingness, which is not the same as missingness in the sales-history join.

The first nonmissing MarkDown1 date is 2011-11-11. Earlier missing records are not assumed to be confirmed zero promotion activity. Forecast imputers fit on training rows only. Forward/backward filling with later observations is not used.

Store-week features repeat across department sales rows after a join. Use the store-week table for markdown averages, economic summaries, and store efficiency. Summing markdowns across joined department rows would multiply the same observation.

The files contain no customer IDs, transaction baskets, product names, geography IDs, unit sales, inventory, lead times, or margin data. Temperature and economic measures are available store-level context, not confirmed regional identifiers. Forecasting targets observed monetary sales and cannot recover lost demand from stockouts.
