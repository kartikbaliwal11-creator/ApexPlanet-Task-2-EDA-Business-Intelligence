# ApexPlanet Data Analytics Internship — Task 2
## Exploratory Data Analysis (EDA) and Business Intelligence

This folder contains five files for Task 2:

1. `sales_analysis_dataset.csv` — sales dataset used for analysis (1,000 rows).
2. `eda_analysis.py` — Python script for descriptive analysis, grouped summaries, correlation, and generated outputs.
3. `business_questions.sql` — seven SQL queries addressing business questions.
4. `dashboard.html` — standalone business intelligence dashboard; open it in a web browser.
5. `README.md` — project guide, findings, and interpretation.

## How to run
Install the required Python packages:

```bash
pip install pandas numpy matplotlib openpyxl
```

Keep the dataset and Python script in the same folder, then run:

```bash
python eda_analysis.py
```

The script creates supporting outputs such as an Excel workbook, SQLite database, and chart images in the same folder. Run the SQL queries against the SQLite table named `sales` (created by the Python script).

## Important data note
The dataset contains 1,000 order rows. Some `Order_ID` values repeat, so row count should not automatically be interpreted as the number of unique orders. January 2026 is only a partial month in the supplied data.


## Key findings

- Total sales revenue: **₹139,399,439.65**.
- Dataset size: **1,000 order rows**, **947 unique customers**, and **5,435 units sold**.
- Highest-revenue category: **Electronics** (₹50,778,581.70; 354 rows).
- Highest-revenue product: **Laptop** (₹25,443,008.51).
- Highest-revenue city: **Patna** (₹19,285,966.89).
- Highest full month: **March 2025** (₹13,059,899.94).
- Average order-row sales: **₹139,399.44**; median: **₹108,594.02**.

## Analysis and interpretation

The analysis covers descriptive statistics, category/product/city comparisons, monthly trends, SQL business questions, and correlation among numeric fields. Total_Sales is expected to be associated with Quantity and Unit_Price because these are components of the sales calculation; correlation does not establish causation. Electronics is the largest revenue category in this dataset and may be a useful starting point for further investigation. Revenue is spread across several cities, so revenue should be considered alongside order volume before prioritizing a city.

## Data quality and caveats

Some `Order_ID` values repeat (992 distinct IDs across 1,000 rows). Therefore, the dashboard reports **order rows**, not distinct orders, unless the intended business grain is confirmed. The data period includes January 2026, but that month contains only 5 records and is partial; do not compare it directly with complete months. Findings are descriptive and apply to the supplied dataset only.
