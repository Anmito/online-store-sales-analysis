import sqlite3
import pandas as pd
from contextlib import closing
from pathlib import Path
import matplotlib.pyplot as plt


## These lines specify the save folders and ensure that the folders exist before the files are saved.
charts_directory = Path("charts")
data_directory = Path("data")

charts_directory.mkdir(exist_ok=True)
data_directory.mkdir(exist_ok=True)

## Let's open the connection to SQL database, 
connection = sqlite3.connect("Onlinestore.db")

query = """
SELECT
    COUNT(*) AS row_count,
    COUNT (DISTINCT invoice_no) AS invoice_count,
    COUNT (DISTINCT customer_id) AS customer_count
FROM transactions;
"""

##  COUNT(*) = counts all rows in the transactions table. AS row_count = Gives the resulting column a clear name. 
##   COUNT (DISTINCT invoice_no) AS invoice_count, = invoice_no can contain multiple products, so the same invoice number may appear in several rows. 
## DISTINCT = removes duplicate values from the count.
##    COUNT (DISTINCT customer_id) AS customer_count = Same thing (customer id may appear in several rows)
## FROM transactions; = This specifies that the calculation is performed using data from the transactions table.

## (SQL’s COUNT function does not include NULL values. If a customer ID is missing from a transaction, it is not included in the customer count.)

## # The database connection is closed automatically when the with block ends.

with closing(sqlite3.connect("Onlinestore.db")) as connection:
    # Send the SQL query to SQLite.
    # Pandas stores the returned result in a DataFrame.
    summary_result = pd.read_sql_query(query, connection)

print("Dataset summary:")
print(summary_result)


quality_query = """
SELECT
    SUM(
        CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END
    ) AS missing_customer_rows,
    
    SUM(
        CASE WHEN invoice_no LIKE 'C%' THEN 1 ELSE 0 END
    ) AS cancelled_rows,

    SUM(
        CASE WHEN quantity <= 0 THEN  1 ELSE 0 END
    ) AS invalid_quantity_rows,
    
    SUM(
        CASE WHEN unit_price <= 0 THEN 1 ELSE 0 END
    ) AS invalid_price_rows
FROM transactions;
"""
## CASE checks every line:
## With this query, we are looking for:
## missing customer IDs
## canceled invoices
## product quantities with zero or negative values
## prices with zero or negative values

with closing(sqlite3.connect("Onlinestore.db")) as connection:
    quality_result = pd.read_sql_query(quality_query, connection)

print("\nData quality:")
print(quality_result)

## Now we will calculate the revenue (quantity x unit_price)
revenue_query = """
SELECT
    country,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM transactions
WHERE quantity > 0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
GROUP BY country
ORDER BY revenue DESC;
"""
## country = we want to see the revenue broken down by country.
## ROUND()= rounds a number. The 2 at the end indicates two decimal places.
## Include only positive product quantities.
## Include only products with a positive price.
## Let's exclude the canceled invoices.
## GROUP BY country = Divide the rows into country-specific groups before calculating revenue.
## ORDER BY revenue DESC; = Sort the results by revenue from highest to lowest.


with closing(sqlite3.connect("Onlinestore.db")) as connection:
    revenue_result = pd.read_sql_query(revenue_query, connection)

print("\nTop 10 countries by revenue:")
print(revenue_result.head(10).to_string(index=False)) ## Prints 1,2,3,4,5,6,7,8,9,10 (without .to_string = 0,1,2,3,4,5,6,7,8,9)


# Let's check the monthly revenue: 
monthly_query = """
SELECT
    strftime('%Y-%m', invoice_date) AS month,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM transactions
WHERE quantity > 0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
GROUP BY strftime('%Y-%m', invoice_date)
ORDER BY month;
"""
## strftime(‘%Y-%m’, invoice_date) = formats the date as 2011-01.
## GROUP BY= creates a single group for each month.
## SUM() = calculates the monthly revenue.
## ORDER BY = month sorts the months in chronological order.

with closing(sqlite3.connect("Onlinestore.db")) as connection:
    monthly_result = pd.read_sql_query(monthly_query, connection)

## Now let’s look at the percentage change:
## pct_change()= compares each month to the previous month. 
## The change for the first month is NaN because there is no previous month to compare it to.

monthly_result["change_percent"] = (
    monthly_result["revenue"].pct_change()*100

).round(2)


print("\nMonthly revenue and change:")
print(monthly_result.to_string(index=False))


## idxmax() finds the index of the row with the highest revenue.
## .loc[...] retrieves the entire row in question.
## :,.2f displays the number with two decimal places and a thousands separator.
best_month = monthly_result.loc[monthly_result["revenue"].idxmax()]



print("\nBest sales month:")
print(f"Month: {best_month['month']}")
print(f"Revenue: £{best_month['revenue']:,.2f}")


products_query = """
SELECT
    stock_code,
    description,
    SUM(quantity) AS units_sold,
    ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM transactions
WHERE quantity >0
    AND unit_price > 0
    AND invoice_no NOT LIKE 'C%'
    AND description IS NOT NULL
    AND stock_code NOT IN ('DOT', 'M', 'POST')
GROUP BY stock_code, description
ORDER BY revenue DESC
LIMIT 10;
"""


## CAST = changes the data type of a value.
## DISTINCT= removes duplicate values during the calculation. For example, COUNT(DISTINCT invoice_no) counts each order
##  number only once, even if an order has multiple product lines.

customers_query = """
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
"""

## MIN = returns the smallest value in the group. MIN(invoice_date) returns the earliest date of an order; the dates of the lines in the
## same order are usually the same.

orders_query = """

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
"""

with closing(sqlite3.connect("Onlinestore.db")) as connection:
    products_result = pd.read_sql_query(
        products_query,
        connection
    )

    customers_result = pd.read_sql_query(
        customers_query,
        connection
    )

    orders_result = pd.read_sql_query(
        orders_query,
        connection
    )

# The connection has been closed at this point.

print("\nTop 10 products by revenue:")
print(products_result.to_string(index=False))

print("\nTop 10 customers by revenue:")
print(customers_result.to_string(index=False))

print("\nTop 10 orders by value:")
print(orders_result.head(10).to_string(index=False))




## Let's save the monthly analysis table as a CSV file and create a line chart of monthly revenue.

monthly_result.to_csv(
    data_directory / "monthly_sales_analysis.csv",
    index=False
)

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_result["month"],
    monthly_result["revenue"],
    marker="o",
    linewidth=2
)

plt.title("Monthly Online Store Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue (£)")
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()

## I also want see the png image.

plt.savefig(
    charts_directory / "monthly_revenue.png",
    dpi=300
)

plt.show()

## Now for the top 10 (products, customers & orders) 
## This reusable function creates and saves horizontal bar charts for all Top 10 analyses.


def save_horizontal_bar_chart(
    data,
    label_column,
    value_column,
    title,
    x_label,
    filename
):
    # Sort values so that the largest bar appears at the top.
    chart_data = data.sort_values(value_column)

    plt.figure(figsize=(12, 7))

    plt.barh(
        chart_data[label_column].astype(str),
        chart_data[value_column]
    )

    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel("")
    plt.grid(axis="x", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        charts_directory / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# Top 10 products by revenue
save_horizontal_bar_chart(
    data=products_result,
    label_column="description",
    value_column="revenue",
    title="Top 10 Products by Revenue",
    x_label="Revenue (£)",
    filename="top_products_by_revenue.png"
)

# Top 10 customers by revenue
save_horizontal_bar_chart(
    data=customers_result,
    label_column="customer_id",
    value_column="revenue",
    title="Top 10 Customers by Revenue",
    x_label="Revenue (£)",
    filename="top_customers_by_revenue.png"
)

# Top 10 orders by value
save_horizontal_bar_chart(
    data=orders_result.head(10),
    label_column="invoice_no",
    value_column="order_total",
    title="Top 10 Orders by Value",
    x_label="Order value (£)",
    filename="top_orders_by_value.png"
)