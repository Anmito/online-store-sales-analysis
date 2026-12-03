import sqlite3
from contextlib import closing

import pandas as pd
from pathlib import Path

DATABASE_FILE = "Onlinestore.db"

## We use table aliases (o, oi, c) and a column alias (order_total)

# FROM defines the main table from which the query starts.

# JOIN = simply, find the rows in the two tables where selected value is the same and placed their data in the same result row.
# INNER JOIN = combines matching rows from two tables.
# Here, orders are connected to their product lines using invoice_no.
# Rows without a matching order or product line are not included.

## FROM orders AS o
## INNER JOIN order_items AS oi
    ## ON o.invoice_no = oi.invoice_no = Join the orders and order_items tables when their “invoice_no” is the same. Include only the matching rows.

# LEFT JOIN keeps every row from the left table, even when no matching
# row is found in the right table.
# Here, orders without a known customer are still included.

# ON defines the condition used to match rows between the tables.

## LEFT JOIN = This includes the customers table in the query. LEFT JOIN means: Keep the order even if no customer is found in the customers table.
## If we dont find the customer, the order is retained, but the customer_id appears as NULL (If we used an INNER JOIN, orders without a customer ID would be completely excluded.)

order_totals_query = """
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
"""

product_country_query = """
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
"""


## JOIN combines data from two tables.
## ON specifies which common key links the rows.
## INNER and LEFT determine what happens to rows that have no matching pair.

customers_without_valid_query = """
SELECT
    c.customer_id
FROM customers AS c
LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id
    AND o.invoice_no NOT LIKE 'C%'
LEFT JOIN order_items AS oi
    ON o.invoice_no = oi.invoice_no
GROUP BY c.customer_id
HAVING COUNT(oi.order_item_id) = 0
ORDER BY c.customer_id;
"""

customer_product_totals_query = """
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
ORDER BY
    c.customer_id,
    units_purchased DESC;
"""

customer_favourite_product_query = """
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
"""


with closing(sqlite3.connect(DATABASE_FILE)) as connection:
    order_totals_result = pd.read_sql_query(
        order_totals_query,
        connection
    )

    product_country_result = pd.read_sql_query(
        product_country_query,
        connection
    )

    customers_without_valid_orders_result = pd.read_sql_query(
        customers_without_valid_query,
        connection
    )

    customer_product_totals_result = pd.read_sql_query(
        customer_product_totals_query,
        connection
    )

    customer_favourite_product_result = pd.read_sql_query(
        customer_favourite_product_query,
        connection
    )

print("\nTop 10 orders by value:")
print(order_totals_result.to_string(index=False))

print("\nTop 10 product-country combinations by revenue:")
print(product_country_result.to_string(index=False))

print("\nCustomers without valid orders:")
print(customers_without_valid_orders_result.to_string(index=False))

print(
    "\nNumber of customers without valid orders:",
    len(customers_without_valid_orders_result)
)

print("\nCustomer-product purchase totals:")
print(
    customer_product_totals_result
    .head(20)
    .to_string(index=False)
)

print("\nCustomer favourite products:")
print(
    customer_favourite_product_result
    .head(20)
    .to_string(index=False)
)

data_directory = Path("data")
data_directory.mkdir(exist_ok=True)

customer_favourite_product_result.to_csv(
    data_directory / "customer_favourite_products.csv",
    index=False
)