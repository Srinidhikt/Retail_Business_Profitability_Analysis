-- ==============================
-- Retail Analysis SQL Script
-- ==============================

-- 1. Drop table if already exists (for clean reloads)
DROP TABLE IF EXISTS sales_cleaned;

-- 2. Recreate sales_cleaned table with correct schema
CREATE TABLE sales_cleaned AS
SELECT
    row_id,
    order_id,
    order_date,
    ship_date,
    ship_mode,
    customer_id,
    customer_name,
    segment,
    city,
    state,
    country,
    postal_code,
    market,
    region,
    product_id,
    category,
    sub_category,  -- fixed column name (renamed from sub-category)
    product_name,
    sales,
    quantity,
    discount,
    profit,
    shipping_cost,
    order_priority
FROM sales_raw;  -- assumes your raw table is named `sales_raw`
-- If not, adjust this table name accordingly

-- ========================================
-- QUERIES FOR REPORTS
-- ========================================

-- 3. Sales & Profit by Category + Sub-category
SELECT category, sub_category,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit,
       ROUND(AVG(profit*100.0/sales), 2) AS avg_margin
FROM sales_cleaned
GROUP BY category, sub_category
ORDER BY total_sales DESC;

-- 4. Top 10 Cities by Sales
SELECT city, state,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit
FROM sales_cleaned
GROUP BY city, state
ORDER BY total_sales DESC
LIMIT 10;

-- 5. Sales by Region
SELECT region,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit
FROM sales_cleaned
GROUP BY region
ORDER BY total_sales DESC;

-- 6. Monthly Sales Trend
SELECT strftime('%Y-%m', order_date) AS month,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit
FROM sales_cleaned
GROUP BY month
ORDER BY month;

-- 7. Top 10 Products by Sales
SELECT product_name,
       category,
       sub_category,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit
FROM sales_cleaned
GROUP BY product_name, category, sub_category
ORDER BY total_sales DESC
LIMIT 10;

-- 8. Customer Segment Analysis
SELECT segment,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit
FROM sales_cleaned
GROUP BY segment
ORDER BY total_sales DESC;

-- 9. Shipping Mode Performance
SELECT ship_mode,
       COUNT(order_id) AS total_orders,
       SUM(sales) AS total_sales,
       SUM(profit) AS total_profit
FROM sales_cleaned
GROUP BY ship_mode
ORDER BY total_orders DESC;
