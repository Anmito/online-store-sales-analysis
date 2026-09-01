## Let's import the libaries that we will use: Sql for querying data and pandas for data manipulation.

import sqlite3
import pandas as pd

EXCEL_FILE = "Online Retail.xlsx"
DATABASE_FILE = "Onlinestore.db"

df = pd.read_excel(EXCEL_FILE)

df.columns = [
    "invoice_no",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "unit_price",
    "customer_id",
    "country",
]

connection = sqlite3.connect(DATABASE_FILE)

df.to_sql(
    "transactions",
    connection,
    if_exists="replace",
    index=False,
)

connection.close()

print(f"Donem {len(df)} rows were saved to the database.")
print(f"Database:{DATABASE_FILE}")

