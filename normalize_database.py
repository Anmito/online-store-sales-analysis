## Here we are going to splits transactions table into four more clearly organized SQL tables. 
import sqlite3
from contextlib import closing

DATABASE_FILE = "Onlinestore.db"

## PRAGMA = command that controls SQLite database settings. Here, it enables foreign key checks for the current database connection.
## cursor =a Python database object used to send SQL commands to an open database connection.

with closing(sqlite3.connect(DATABASE_FILE)) as connection:
    connection.execute("PRAGMA foreign_keys = ON;")

    cursor = connection.cursor()

    # Remove only previously generated normalized tables.
    cursor.executescript("""
    DROP TABLE IF EXISTS order_items;
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;
    """)

# In the first part, we create an empty array and define its structure:

# PRIMARY KEY = uniquely identifies each row in a table.
# For example, each customer must have a unique customer_id.

## FOREIGN KEY = links a row to an existing row in another table. Example: invoice 1234 belongs to customer 1111.
## It prevents references to data that does not exist.

# REFERENCES = specifies the table and column where the foreign key
# value must exist.

# In the orders table:
# FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
# = The customer_id must exist in the customers table.

# FOREIGN KEY (stock_code) REFERENCES products(stock_code)
# = Each order line must refer to an existing product.

## Who is the customer?  ->  customers  =  customer_id
## What is the product? ->   products  =  stock_code, description
## When was the order placed, and by whom? ->    orders  =  invoice_no, invoice_date, customer_id, country
## What was purchased in the order?  -> order_items  =  invoice_no, stock_code, quantity, unit_price

## customers = the name of the table we created, customer_id = the customer ID)

    cursor.executescript("""
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY
    );

    CREATE TABLE products (
        stock_code TEXT PRIMARY KEY,
        description TEXT    
    );

    CREATE TABLE orders (
        invoice_no TEXT PRIMARY KEY,
        invoice_date TEXT,
        customer_id INTEGER,
        country TEXT,
        FOREIGN KEY (customer_id)
            REFERENCES customers(customer_id)
    );

    CREATE TABLE order_items (
        order_item_id INTEGER PRIMARY KEY,
        invoice_no TEXT NOT NULL,
        stock_code TEXT NOT NULL,
        quantity INTEGER,
        unit_price REAL,
        FOREIGN KEY (invoice_no)
            REFERENCES orders(invoice_no),
        FOREIGN KEY (stock_code)
            REFERENCES products(stock_code)
    );
    """)

## Next, we Retrieve all the different customer IDs from the “transactions” table and add them to the “customers” table.
## DISTINCT keeps each customer ID only once (because we have same customer many times on our excel).
## while GROUP BY combines rows for each product and COALESCE replaces a missing description with "Unknown". (COALESCE('RED MUG', 'Unknown') -> RED MUG & COALESCE(NULL, 'Unknown') -> Unknown)
    # Insert unique customers:

    cursor.execute("""
    INSERT INTO customers (customer_id)
    SELECT DISTINCT CAST(customer_id AS INTEGER)
    FROM transactions
    WHERE customer_id IS NOT NULL;
    """)

    # Insert unique products:

    cursor.execute("""
    INSERT INTO products (stock_code, description)
    SELECT 
        stock_code,
        COALESCE(MAX(description), 'Unknown')   
    FROM transactions
    WHERE stock_code IS NOT NULL
    GROUP BY stock_code
    """)

    ### Insert one row for each invoice.

    ## GROUP BY invoice_no combines all product lines from the same invoice.
    ## Example: customer IDs 1111, 1111 and 1111 on invoice 1001 become
    ## one order row with customer ID 1111.
    ## MIN and MAX select one repeated order-level value from each invoice group.
    ## CAST converts the customer ID from a decimal to an integer (1111.0 -> 1111).

    ## For the date, “MIN” logically refers to the earliest possible time for the order.
    ## For the customer and the country, “MAX” is simply a way to select a single recurring value.

    cursor.execute("""
    INSERT INTO orders (invoice_no, invoice_date, customer_id, country)
    SELECT
        invoice_no,
        MIN(invoice_date),
        CAST(MAX(customer_id) AS INTEGER),
        MAX(country)
    FROM transactions
    WHERE invoice_no IS NOT NULL
    GROUP BY invoice_no;
    """)

    ### Insert the individual product lines.

    cursor.execute("""
    INSERT INTO order_items (order_item_id, invoice_no, stock_code, quantity, unit_price)
    SELECT
        rowid,
        invoice_no,
        stock_code,
        quantity,
        unit_price
FROM transactions
WHERE invoice_no IS NOT NULL
    AND stock_code IS NOT NULL;
    """)

    connection.commit()

    # Validate the new tables.
    table_names = [
        "customers",
        "products",
        "orders",
        "order_items",
    ]

    print("Normalized tables created:")

    ## The for loop iterates through all the database tables in the table_names list and prints the number of rows in each table.

    for table_name in table_names:
        row_count = connection.execute(
            f"SELECT COUNT(*) FROM {table_name};"
        ).fetchone()[0]

        print(f"{table_name}: {row_count} rows")


 