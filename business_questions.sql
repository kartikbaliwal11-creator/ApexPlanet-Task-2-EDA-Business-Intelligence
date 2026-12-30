-- ApexPlanet Task 2: SQLite queries. Import sales_analysis_dataset.csv as table `sales`.

-- Q1. What is total revenue, order count, and average order value?
SELECT COUNT(*) AS order_rows, ROUND(SUM(Total_Sales),2) AS total_revenue, ROUND(AVG(Total_Sales),2) AS average_order_value FROM sales;

-- Q2. Which five product categories generate the most revenue?
SELECT Category, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY Category ORDER BY revenue DESC LIMIT 5;

-- Q3. What are the top five products by revenue?
SELECT Product, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY Product ORDER BY revenue DESC LIMIT 5;

-- Q4. What is the monthly revenue trend?
SELECT strftime('%Y-%m', Order_Date) AS month, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY month ORDER BY month;

-- Q5. Which cities contribute the most revenue?
SELECT City, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY City ORDER BY revenue DESC;

-- Q6. How do revenue and order volume compare by gender?
SELECT Gender, COUNT(*) AS orders, ROUND(SUM(Total_Sales),2) AS revenue, ROUND(AVG(Total_Sales),2) AS average_order_value FROM sales GROUP BY Gender ORDER BY revenue DESC;

-- Q7. What is the average age and average order value by customer age group?
SELECT CASE WHEN Age < 25 THEN '18-24' WHEN Age < 35 THEN '25-34' WHEN Age < 45 THEN '35-44' WHEN Age < 55 THEN '45-54' ELSE '55-65' END AS age_group, COUNT(*) AS orders, ROUND(AVG(Age),1) AS average_age, ROUND(AVG(Total_Sales),2) AS average_order_value, ROUND(SUM(Total_Sales),2) AS revenue FROM sales GROUP BY age_group ORDER BY MIN(Age);

