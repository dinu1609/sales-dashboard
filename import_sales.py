
import csv
import sqlite3

# Connect to SQLite database
conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

# Create sales table
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    order_id TEXT PRIMARY KEY,
    order_date TEXT,
    product TEXT,
    quantity INTEGER,
    unit_price REAL,
    total_sales REAL,
    region TEXT,
    customer_type TEXT,
    payment_method TEXT
)
""")

# Clear previous records when importing again
cursor.execute("DELETE FROM sales")

# Read CSV file
with open("data/sales_data.csv", "r", newline="") as file:
    reader = csv.DictReader(file)

    records = []

    for row in reader:
        records.append((
            row["Order_ID"],
            row["Order_Date"],
            row["Product"],
            int(row["Quantity"]),
            float(row["Unit_Price"]),
            float(row["Total_Sales"]),
            row["Region"],
            row["Customer_Type"],
            row["Payment_Method"]
        ))

# Insert records into database
cursor.executemany("""
INSERT INTO sales VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", records)

conn.commit()

print("Database created successfully!")
print("Total records imported:", len(records))

conn.close()
