-- name: kpi_summary
SELECT COUNT(*) AS orders,
       SUM(quantity) AS units_sold,
       ROUND(SUM(amount), 2) AS total_sales,
       ROUND(SUM(amount) / COUNT(*), 2) AS avg_order_value
FROM sales;

-- name: top_10_products
SELECT product, SUM(quantity) AS units_sold,
       ROUND(SUM(amount), 2) AS total_sales
FROM sales
GROUP BY product
ORDER BY total_sales DESC
LIMIT 10;

-- name: monthly_trend
SELECT year_month, ROUND(SUM(amount), 2) AS total_sales,
       COUNT(*) AS orders
FROM sales
GROUP BY year_month
ORDER BY year_month;

-- name: sales_by_region
SELECT region, ROUND(SUM(amount), 2) AS total_sales,
       COUNT(*) AS orders
FROM sales
GROUP BY region
ORDER BY total_sales DESC;

-- name: region_month_matrix
SELECT region, year_month, ROUND(SUM(amount), 2) AS total_sales
FROM sales
GROUP BY region, year_month
ORDER BY region, year_month;

-- name: sales_by_category
SELECT category, ROUND(SUM(amount), 2) AS total_sales
FROM sales
GROUP BY category
ORDER BY total_sales DESC;
