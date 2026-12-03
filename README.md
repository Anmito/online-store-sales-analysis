# Online Store analysis
## Project overview

In this project, I imported the UCI Online Retail dataset from an Excel file into an SQLite database using Python and Pandas. The dataset was stored in a database table called transactions.

I used SQL queries to examine the size and quality of the dataset. The dataset contains 541,909 transaction rows, 25,900 unique invoices, and 4,372 identified customers.

## Data quality

The analysis found:
135,080 rows with a missing customer ID
9,288 rows belonging to cancelled invoices
10,624 rows with a zero or negative quantity
2,517 rows with a zero or negative unit price

Some rows may belong to more than one of these categories. For example, a cancelled transaction can have both an invoice number beginning with C and a negative quantity.

## Tools and methods

The SQL queries were executed through Python using pd.read_sql_query(), and the results were stored in Pandas DataFrames. The database connection was handled with closing() so that it was closed automatically after the queries were completed.

Before calculating revenue, cancelled transactions and rows with non-positive quantities or prices should be excluded. Revenue can then be calculated using the formula:

revenue = quantity × unit_price

## Revenue by country

After excluding cancelled transactions and rows with non-positive quantities or prices, I calculated revenue by country. The United Kingdom generated the highest revenue at approximately £9.03 million. The Netherlands, EIRE, Germany, France, and Australia were the next highest-revenue countries. The results show that sales were strongly concentrated in the United Kingdom.

November 2011 generated the highest monthly revenue at approximately £1.51 million. Revenue increased strongly between August and November. December 2011 should not be compared directly with complete months because the dataset only contains transactions up to 9 December 2011.

## Monthly revenue

November 2011 generated the highest monthly revenue at approximately £1.51 million. Revenue increased strongly between August and November 2011.

December 2011 contains transactions only through 9 December. Its revenue should therefore not be compared directly with revenue from complete months.

## Top products by revenue

![Top products by revenue](charts/top_products_by_revenue.png) 

REGENCY CAKESTAND 3 TIER generated the highest product revenue at approximately £174,485. PAPER CRAFT, LITTLE BIRDIE had the highest number of units sold, mainly because of one exceptionally large order. This demonstrates that the highest sales quantity does not necessarily produce the highest revenue.

This demonstrates that the highest sales quantity does not necessarily produce the highest revenue. Product prices and unusually large individual orders can significantly affect the rankings.

!!! Postage and manual transaction codes were excluded because they do not represent physical products !!!

## Top 10 Customers by revenue

![Top customers by revenue](charts/top_customers_by_revenue.png)

Customer 14646 generated the highest total revenue at approximately £280,206 from 73 orders. Customer 18102 ranked second with approximately £259,657 from 60 orders.

The number of orders did not always correspond with total revenue. For example, customer 14911 placed 201 orders but ranked fifth by revenue. Customer 16446 generated approximately £168,473 from only two orders, while customer 12346 generated approximately £77,184 from a single order.

These results demonstrate that a customer can generate high revenue through either frequent purchases or a small number of exceptionally large orders.

## Top 10 orders by value

![Top orders by value](charts/top_orders_by_value.png)

Invoice 581483 was the highest-value order at approximately £168,470. It was placed by customer 16446 and contained the exceptionally large PAPER CRAFT, LITTLE BIRDIE transaction.

Invoice 541431 was the second-highest-value order at approximately £77,184 and represented customer 12346's only non-cancelled order in the analysis.

Two of the ten highest-value orders had no customer ID. Their order values could still be calculated, but the orders could not be linked to an identified customer. This highlights how missing customer information can limit customer-level analysis.

Files:
import_data.py imports the Excel dataset into SQLite.
sales_analysis.py executes the analysis and creates the output files.
analysis.sql contains the SQL queries used in the project.
data/monthly_sales_analysis.csv contains the monthly results.
charts/monthly_revenue.png contains the monthly revenue visualization.

The original Excel dataset and generated SQLite database are excluded from the repository through .gitignore.


## Database normalization

The original transactions table was divided into four normalized tables: customers, products, orders, and order_items. Primary keys were used to identify individual rows, while foreign keys were used to define and validate relationships between the tables.

The normalized database contains 4,372 customers, 4,070 products, 25,900 orders, and 541,909 order item rows.

## Advanced JOIN analysis

I used INNER JOIN to connect orders with their product lines through matching invoice numbers. I also used LEFT JOIN to connect orders with customers while preserving orders with missing customer information.

The normalized tables produced the same Top 10 order values as the original transactions table. This helped verify that the data was transferred and joined correctly.
I also joined the orders, order_items, and products tables to calculate units sold, order counts, and revenue for product-country combinations. Stock codes were used as the primary product identifiers because product descriptions were not fully standardized in the source data.

## Customers without valid orders

I used LEFT JOIN, GROUP BY, and HAVING to identify customers with no valid purchases. The analysis identified 33 customers, approximately 0.75% of all identified customers, who had no valid non-cancelled purchases with positive quantities and prices.

## customer's favorite product

Each customer's favorite product was defined as the product they purchased in the highest total quantity.

Customer 16446 had the largest favorite-product quantity, purchasing 80,995 units of product 23843. Customer 12346 ranked second, purchasing 74,215 units of product 23166. Both results were driven by exceptionally large individual orders and should therefore be interpreted as outliers rather than typical purchasing behavior.

Other notable results included customer 17949 purchasing 11,692 units of product 22197 and customers 16333 and 16422 each purchasing 10,080 units of their respective favorite products.