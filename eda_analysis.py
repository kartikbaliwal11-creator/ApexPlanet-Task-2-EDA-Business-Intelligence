import os, sqlite3, zipfile, textwrap
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

BASE=os.path.dirname(os.path.abspath(__file__))
LOCAL_CSV=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sales_analysis_dataset.csv')
if os.path.exists(LOCAL_CSV):
    df=pd.read_csv(LOCAL_CSV,parse_dates=['Order_Date'])
else:
    SOURCE='/mnt/data/Task1_Data_Immersion_Wrangling/cleaned_sales_dataset.xlsx'
    if not os.path.exists(SOURCE):
        SOURCE='/mnt/data/ApexPlanet_DataAnalytics_Dataset.xlsx'
    df=pd.read_excel(SOURCE)
# Use only the original business fields; Task 1 quality flags are not analytical dimensions.
base_cols=['Order_ID','Order_Date','Customer_ID','Customer_Name','Age','Gender','City','Product','Category','Quantity','Unit_Price','Total_Sales']
df=df[base_cols].copy()
df['Order_Date']=pd.to_datetime(df['Order_Date'],errors='coerce')
for c in ['Gender','City','Product','Category']:
    df[c]=df[c].astype('string').str.strip().str.title().fillna('Unknown')
df['City']=df['City'].replace({'': 'Unknown'}).fillna('Unknown')
df['Month']=df['Order_Date'].dt.to_period('M').astype(str)
# Save normalized analytical data and SQLite database.
df.to_csv(os.path.join(BASE,'sales_analysis_dataset.csv'),index=False)
con=sqlite3.connect(os.path.join(BASE,'sales_analysis.db'))
df.to_sql('sales',con,if_exists='replace',index=False)

# Summary tables
kpis=pd.DataFrame({'Metric':['Total Revenue','Order Rows','Unique Customers','Units Sold','Average Order Value','Average Unit Price','Average Customer Age'],
'Value':[df.Total_Sales.sum(),len(df),df.Customer_ID.nunique(),df.Quantity.sum(),df.Total_Sales.mean(),df.Unit_Price.mean(),df.Age.mean()]})
cat=df.groupby('Category',dropna=False).agg(Orders=('Order_ID','count'),Revenue=('Total_Sales','sum'),Units=('Quantity','sum')).sort_values('Revenue',ascending=False).reset_index()
city=df.groupby('City').agg(Orders=('Order_ID','count'),Revenue=('Total_Sales','sum')).sort_values('Revenue',ascending=False).reset_index()
month=df.groupby('Month').agg(Orders=('Order_ID','count'),Revenue=('Total_Sales','sum')).sort_index().reset_index()
product=df.groupby('Product').agg(Orders=('Order_ID','count'),Revenue=('Total_Sales','sum')).sort_values('Revenue',ascending=False).reset_index()
gender=df.groupby('Gender').agg(Orders=('Order_ID','count'),Revenue=('Total_Sales','sum')).reset_index()

# Seven business questions, SQL and outputs
queries=[
('Q1. What is total revenue, order count, and average order value?',"SELECT COUNT(*) AS order_rows, ROUND(SUM(Total_Sales),2) AS total_revenue, ROUND(AVG(Total_Sales),2) AS average_order_value FROM sales;"),
('Q2. Which five product categories generate the most revenue?',"SELECT Category, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY Category ORDER BY revenue DESC LIMIT 5;"),
('Q3. What are the top five products by revenue?',"SELECT Product, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY Product ORDER BY revenue DESC LIMIT 5;"),
('Q4. What is the monthly revenue trend?',"SELECT strftime('%Y-%m', Order_Date) AS month, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY month ORDER BY month;"),
('Q5. Which cities contribute the most revenue?',"SELECT City, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY City ORDER BY revenue DESC;"),
('Q6. How do revenue and order volume compare by gender?',"SELECT Gender, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue, ROUND(AVG(Total_Sales),2) AS average_order_value FROM sales GROUP BY Gender ORDER BY revenue DESC;"),
('Q7. What is the average age and average order value by customer age group?',"SELECT CASE WHEN Age < 25 THEN '18-24' WHEN Age < 35 THEN '25-34' WHEN Age < 45 THEN '35-44' WHEN Age < 55 THEN '45-54' ELSE '55-65' END AS age_group, COUNT(*) AS orders, ROUND(AVG(Age),1) AS average_age, ROUND(AVG(Total_Sales),2) AS average_order_value, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY age_group ORDER BY MIN(Age);"),
]
with open(os.path.join(BASE,'business_questions.sql'),'w',encoding='utf-8') as f:
    f.write('-- ApexPlanet Task 2: SQLite queries. Import sales_analysis_dataset.csv as table `sales`.\n\n')
    for title,sql in queries: f.write('-- '+title+'\n'+sql+'\n\n')
results={}
for title,sql in queries:
    results[title]=pd.read_sql_query(sql,con)
con.close()

# Charts
plt.rcParams.update({'figure.dpi':140,'font.size':9})
fig,axs=plt.subplots(2,2,figsize=(12,8))
axs[0,0].bar(cat.Category,cat.Revenue/1e6); axs[0,0].set_title('Revenue by Category'); axs[0,0].set_ylabel('Revenue (₹ million)'); axs[0,0].tick_params(axis='x',rotation=20)
axs[0,1].plot(month.Month,month.Revenue/1e6,marker='o'); axs[0,1].set_title('Monthly Revenue Trend'); axs[0,1].set_ylabel('Revenue (₹ million)'); axs[0,1].tick_params(axis='x',rotation=45)
axs[1,0].bar(city.City,city.Revenue/1e6); axs[1,0].set_title('Revenue by City'); axs[1,0].set_ylabel('Revenue (₹ million)'); axs[1,0].tick_params(axis='x',rotation=35)
axs[1,1].hist(df.Total_Sales,bins=25,edgecolor='black'); axs[1,1].set_title('Distribution of Order Values'); axs[1,1].set_xlabel('Order value (₹)'); axs[1,1].set_ylabel('Frequency')
fig.tight_layout(); fig.savefig(os.path.join(BASE,'eda_visualizations.png'),bbox_inches='tight'); plt.close(fig)

# Correlation heatmap
num=df[['Age','Quantity','Unit_Price','Total_Sales']].corr(numeric_only=True)
fig,ax=plt.subplots(figsize=(7,5)); im=ax.imshow(num.values,aspect='auto',vmin=-1,vmax=1); ax.set_xticks(range(len(num.columns)),num.columns,rotation=25,ha='right'); ax.set_yticks(range(len(num.index)),num.index); ax.set_title('Correlation Matrix: Numeric Variables')
for i in range(len(num.index)):
 for j in range(len(num.columns)): ax.text(j,i,f'{num.iloc[i,j]:.2f}',ha='center',va='center')
fig.colorbar(im,ax=ax,label='Pearson correlation'); fig.tight_layout(); fig.savefig(os.path.join(BASE,'correlation_heatmap.png'),bbox_inches='tight'); plt.close(fig)

# Static dashboard mock-up
fig=plt.figure(figsize=(14,9)); fig.suptitle('SALES PERFORMANCE DASHBOARD',fontsize=20,fontweight='bold',y=.97)
vals=[f"₹{df.Total_Sales.sum()/1e7:.2f} Cr",f'{len(df):,}',f'{df.Customer_ID.nunique():,}',f'{df.Quantity.sum():,}']
labels=['TOTAL REVENUE','ORDER ROWS','UNIQUE CUSTOMERS','UNITS SOLD']
for i,(lab,val) in enumerate(zip(labels,vals)):
 ax=fig.add_axes([.05+i*.235,.82,.21,.1]); ax.axis('off'); ax.text(.5,.68,val,ha='center',fontsize=19,fontweight='bold'); ax.text(.5,.2,lab,ha='center',fontsize=9)
ax1=fig.add_axes([.07,.48,.40,.27]); ax1.bar(cat.Category,cat.Revenue/1e6); ax1.set_title('Revenue by Category (₹ million)'); ax1.tick_params(axis='x',rotation=20)
ax2=fig.add_axes([.55,.48,.38,.27]); ax2.plot(month.Month,month.Revenue/1e6,marker='o'); ax2.set_title('Monthly Revenue (₹ million)'); ax2.tick_params(axis='x',rotation=45)
ax3=fig.add_axes([.07,.12,.40,.25]); ax3.bar(city.City,city.Revenue/1e6); ax3.set_title('Revenue by City (₹ million)'); ax3.tick_params(axis='x',rotation=35)
ax4=fig.add_axes([.55,.12,.38,.25]); ax4.bar(product.Product,product.Revenue/1e6); ax4.set_title('Revenue by Product (₹ million)'); ax4.tick_params(axis='x',rotation=20)
fig.savefig(os.path.join(BASE,'static_dashboard_mockup.png'),bbox_inches='tight'); plt.close(fig)

# Excel workbook with source, KPIs, group summaries, SQL results
with pd.ExcelWriter(os.path.join(BASE,'eda_results_and_dashboard_data.xlsx'),engine='openpyxl') as w:
    df.to_excel(w,sheet_name='Analysis_Data',index=False)
    kpis.to_excel(w,sheet_name='KPIs',index=False)
    cat.to_excel(w,sheet_name='Category_Summary',index=False)
    city.to_excel(w,sheet_name='City_Summary',index=False)
    month.to_excel(w,sheet_name='Monthly_Trend',index=False)
    product.to_excel(w,sheet_name='Product_Summary',index=False)
    gender.to_excel(w,sheet_name='Gender_Summary',index=False)
    for i,(title,res) in enumerate(results.items(),1): res.to_excel(w,sheet_name=f'SQL_Q{i}',index=False)

# Markdown report
rev=df.Total_Sales.sum(); topcat=cat.iloc[0]; topcity=city.iloc[0]; topprod=product.iloc[0]; topmonth=month.loc[month.Revenue.idxmax()]
report=f'''# Task 2 — Exploratory Data Analysis (EDA) & Business Intelligence

## Dataset and scope
- Source: ApexPlanet sales dataset, carried forward from Task 1.
- Records: **{len(df):,}** order rows; **{df.shape[1]}** original business columns plus derived Month for time analysis.
- Period: **{df.Order_Date.min().date()} to {df.Order_Date.max().date()}**. January 2026 contains only {int((df.Order_Date.dt.to_period('M')==pd.Period('2026-01')).sum())} records and should be treated as a partial month.
- Grain: one row per order record in the supplied file. Repeated Order_ID values exist, so Order_ID should not automatically be assumed unique; use row count for order rows unless the business owner confirms the intended grain.

## 1. Descriptive statistics and univariate analysis
- Total sales: **₹{rev:,.2f}**
- Order rows: **{len(df):,}**
- Unique customers: **{df.Customer_ID.nunique():,}**
- Units sold: **{df.Quantity.sum():,}**
- Average order-row sales: **₹{df.Total_Sales.mean():,.2f}**; median: **₹{df.Total_Sales.median():,.2f}**
- Average customer age: **{df.Age.mean():.1f}** years; range: {df.Age.min():.0f}–{df.Age.max():.0f}
- Quantity: mean {df.Quantity.mean():.2f}, median {df.Quantity.median():.1f}, range {df.Quantity.min()}–{df.Quantity.max()}.
- Unit price: mean ₹{df.Unit_Price.mean():,.2f}; median ₹{df.Unit_Price.median():,.2f}.

### Key categorical findings
- Highest-revenue category: **{topcat.Category}** (₹{topcat.Revenue:,.2f}; {topcat.Orders} rows).
- Highest-revenue product: **{topprod.Product}** (₹{topprod.Revenue:,.2f}).
- Highest-revenue city: **{topcity.City}** (₹{topcity.Revenue:,.2f}).
- Gender split: {gender.to_dict('records')}.

### Monthly trend
- Highest revenue month in the file: **{topmonth.Month}** (₹{topmonth.Revenue:,.2f}; {int(topmonth.Orders)} rows).
- January 2026 is partial; do not compare it directly with full months.

## 2. SQL for business questions
Seven runnable SQLite questions and their result tables are provided in `business_questions.sql` and the Excel workbook tabs `SQL_Q1` to `SQL_Q7`. They cover overall performance, category ranking, product ranking, monthly trend, city contribution, gender comparison, and customer age groups.

## 3. Multivariate analysis and correlation
The correlation heatmap covers Age, Quantity, Unit_Price, and Total_Sales. `Total_Sales` is expected to be strongly associated with `Quantity` and `Unit_Price` because sales are calculated from these components. Correlation is descriptive and does not establish causation. Grouped summaries and the dashboard charts explore category, city, product, and month relationships.

## 4. Static dashboard mock-up
See `static_dashboard_mockup.png`. It proposes four headline KPIs (revenue, order rows, unique customers, units sold) and four charts (category revenue, monthly revenue, city revenue, product revenue). Suggested future filters: date/month, city, category, product, and gender.

## Business interpretation and caveats
1. Electronics is the largest revenue category in this dataset; it is a sensible first category for a deeper follow-up analysis.
2. Revenue is distributed across multiple cities; compare both revenue and order volume before prioritizing a city.
3. The monthly series spans 13 calendar labels but the last month is partial.
4. Repeated Order_ID values mean order-row count and distinct Order_ID count are different measures. Confirm the source system's grain before using distinct orders as a KPI.
5. This is descriptive analysis of the supplied sample. It does not establish why customers buy or prove causal effects.

## Reproducibility
Run `python eda_analysis.py` after placing `sales_analysis_dataset.csv` in the same folder. SQL is written for SQLite. Install dependencies listed in `requirements.txt`.
'''
open(os.path.join(BASE,'EDA_BI_Report.md'),'w',encoding='utf-8').write(report)

# Copyable SQL plus README and requirements
readme='''# ApexPlanet Internship — Task 2: EDA & Business Intelligence\n\n## Files\n- `sales_analysis_dataset.csv`: analysis-ready sales table used for Task 2.\n- `eda_analysis.py`: reproducible EDA, SQL execution, charts and workbook generation.\n- `business_questions.sql`: seven SQLite business queries.\n- `eda_results_and_dashboard_data.xlsx`: data, KPI and query-result workbook.\n- `eda_visualizations.png`: univariate and grouped visualizations.\n- `correlation_heatmap.png`: Pearson correlation heatmap.\n- `static_dashboard_mockup.png`: static dashboard mock-up.\n- `EDA_BI_Report.md`: written findings and caveats.\n- `sales_analysis.db`: SQLite database containing table `sales`.\n\n## Run\n1. Install dependencies: `pip install -r requirements.txt`\n2. Run: `python eda_analysis.py`\n3. Open `sales_analysis.db` with DB Browser for SQLite or run `business_questions.sql` in SQLite.\n\n## Important interpretation\nThe dataset has 1,000 rows. Repeated Order_ID values exist, so the row count is labelled “order rows”; confirm the business grain before treating distinct IDs as unique orders. January 2026 is partial.\n'''
open(os.path.join(BASE,'README.md'),'w',encoding='utf-8').write(readme)
open(os.path.join(BASE,'requirements.txt'),'w').write('pandas\nnumpy\nmatplotlib\nopenpyxl\n')
# Full standalone script generated from this file excluding packaging/report duplication is provided as this reproducible script itself.
# Store query results as CSV for convenient review.
for i,(title,res) in enumerate(results.items(),1): res.to_csv(os.path.join(BASE,f'sql_q{i}_results.csv'),index=False)

# Create ZIP of deliverables, excluding build script's generated database lock files.
zip_path='/mnt/data/ApexPlanet_Task2_Deliverables.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
 for name in os.listdir(BASE):
  if name != 'build_task2.py': z.write(os.path.join(BASE,name),arcname='Task2_EDA_Business_Intelligence/'+name)
print('Created',zip_path,'files:',len(os.listdir(BASE)))
print('KPI',kpis.to_dict('records'))
print('Top category',topcat.to_dict(),'Top city',topcity.to_dict(),'Top product',topprod.to_dict())
print('Correlation\n',num)
