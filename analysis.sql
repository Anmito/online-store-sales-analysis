--  Dataset summary --

SELECT
    COUNT(*) AS row_count,
    COUNT(DISTINCT invoice_no) AS invoice_count,
    COUNT(DISTINCT customer_id) AS customer_count
FROM transactions;


-- Data quality analysis --

SELECT
    SUM(CASE
        WHEN customer_id IS NULL THEN 1
        ELSE 0
    END) AS missing_customer_rows,

    SUM(CASE
        WHEN invoice_no LIKE 'C%' THEN 1
        ELSE 0
    END) AS cancelled_rows,

    SUM(CASE
        WHEN quantity <= 0 THEN 1
        ELSE 0
    END) AS invalid_quantity_rows,

    SUM(CASE
        WHEN unit_price <= 0 THEN 1
        ELSE 0
    END) AS invalid_price_rows
FROM transactions;


-- Revenue by country --

SELECT
    country,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM transactions
WHERE quantity > 0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
GROUP BY country
ORDER BY revenue DESC;


-- Monthly revenue --

SELECT
    strftime('%Y-%m', invoice_date) AS month,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM transactions
WHERE quantity > 0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
GROUP BY strftime('%Y-%m', invoice_date)
ORDER BY month;

-- Top 10 products by revenue --

SELECT
    stock_code,
    description,
    SUM(quantity) AS units_sold,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM transactions
WHERE quantity > 0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
    AND description IS NOT NULL
    AND stock_code NOT IN ('DOT', 'M', 'POST')
GROUP BY stock_code, description
ORDER BY revenue DESC
LIMIT 10;



-- Top 10 Customers by revenue --

SELECT
    CAST(customer_id AS INTEGER) AS customer_id,
    COUNT(DISTINCT invoice_no) AS order_count,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM transactions
WHERE customer_id IS NOT NULL
    AND quantity > 0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
GROUP BY customer_id
ORDER BY revenue DESC
LIMIT 10;

-- Top 10 orders by value --

SELECT
    invoice_no,
    MIN(invoice_date) AS invoice_date,
    CAST(customer_id AS INTEGER) AS customer_id,
    country,
    ROUND(SUM(quantity * unit_price), 2) AS order_total
FROM transactions
WHERE quantity > 0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
GROUP BY invoice_no, customer_id, country
ORDER BY order_total DESC;

