
-- 1. Total number of orders
SELECT COUNT(*) AS total_orders
FROM sales;

-- 2. Total revenue
SELECT SUM(total_sales) AS total_revenue
FROM sales;

-- 3. Total quantity sold
SELECT SUM(quantity) AS total_quantity
FROM sales;

-- 4. Revenue by product
SELECT product,
       SUM(total_sales) AS revenue
FROM sales
GROUP BY product
ORDER BY revenue DESC;

-- 5. Revenue by region
SELECT region,
       SUM(total_sales) AS revenue
FROM sales
GROUP BY region
ORDER BY revenue DESC;

-- 6. Payment method analysis
SELECT payment_method,
       COUNT(*) AS total_orders
FROM sales
GROUP BY payment_method
ORDER BY total_orders DESC;
