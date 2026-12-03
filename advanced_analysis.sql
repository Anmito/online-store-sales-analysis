
-- Top 10 orders by value: --

SELECT
    o.invoice_no,
    o.invoice_date,
    c.customer_id,
    o.country,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS order_total
FROM orders AS o
INNER JOIN order_items AS oi
    ON o.invoice_no = oi.invoice_no
LEFT JOIN customers AS c
    ON o.customer_id = c.customer_id
WHERE oi.quantity > 0
    AND oi.unit_price > 0
    AND o.invoice_no NOT LIKE 'C%'
GROUP BY
    o.invoice_no,
    o.invoice_date,
    c.customer_id,
    o.country
ORDER BY order_total DESC
LIMIT 10;



-- The best product-country combinations based on revenue --

SELECT
    o.country,
    p.stock_code,
    SUM(oi.quantity) AS units_sold,
    COUNT(DISTINCT o.invoice_no) AS order_count,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM orders AS o
INNER JOIN order_items AS oi
    ON o.invoice_no = oi.invoice_no
INNER JOIN products AS p
    ON oi.stock_code = p.stock_code
WHERE oi.quantity > 0
    AND oi.unit_price > 0
    AND o.invoice_no NOT LIKE 'C%'
    AND p.stock_code NOT IN ('DOT', 'M', 'POST')
GROUP BY
    o.country,
    p.stock_code
ORDER BY revenue DESC
LIMIT 10;

-- Customers for whom no approved product lines can be found --

SELECT
    c.customer_id
FROM customers AS c
LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id
    AND o.invoice_no NOT LIKE 'C%'
LEFT JOIN order_items AS oi
    ON o.invoice_no = oi.invoice_no
    AND oi.quantity > 0
    AND oi.unit_price > 0
GROUP BY c.customer_id
HAVING COUNT(oi.order_item_id) = 0
ORDER BY c.customer_id;

-- customer's favorite product --

WITH customer_product_totals AS (
    SELECT
        c.customer_id,
        oi.stock_code,
        SUM(oi.quantity) AS units_purchased
    FROM customers AS c
    INNER JOIN orders AS o
        ON c.customer_id = o.customer_id
    INNER JOIN order_items AS oi
        ON o.invoice_no = oi.invoice_no
    WHERE oi.quantity > 0
        AND oi.unit_price > 0
        AND o.invoice_no NOT LIKE 'C%'
        AND oi.stock_code NOT IN ('DOT', 'M', 'POST')
    GROUP BY
        c.customer_id,
        oi.stock_code
),
ranked_products AS (
    SELECT
        customer_id,
        stock_code,
        units_purchased,
        RANK() OVER (
            PARTITION BY customer_id
            ORDER BY units_purchased DESC
        ) AS product_rank
    FROM customer_product_totals
)
SELECT
    customer_id,
    stock_code,
    units_purchased,
    product_rank
FROM ranked_products
WHERE product_rank = 1
ORDER BY units_purchased DESC;

