DROP VIEW IF EXISTS monthly_sales;
DROP TABLE IF EXISTS sales;

CREATE TABLE sales (
    order_id VARCHAR(20) PRIMARY KEY,
    order_date DATE NOT NULL,
    year_month VARCHAR(7) NOT NULL,
    product VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    region VARCHAR(20) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10,2) NOT NULL,
    discount NUMERIC(4,2) NOT NULL,
    amount NUMERIC(12,2) NOT NULL
);

CREATE VIEW monthly_sales AS
SELECT year_month, SUM(amount) AS total_sales, COUNT(*) AS orders
FROM sales
GROUP BY year_month;
