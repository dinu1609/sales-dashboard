
import csv
import random
from datetime import datetime, timedelta

random.seed(42)

products = {
    "Laptop": 55000,
    "Mobile": 25000,
    "Headphones": 2000,
    "Keyboard": 1500,
    "Monitor": 12000
}

regions = ["South", "North", "East", "West"]
customers = ["Retail", "Corporate", "Wholesale"]
payment_methods = ["UPI", "Card", "Cash", "Net Banking"]

start_date = datetime(2025, 1, 1)

with open("data/sales_data.csv", "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Order_ID", "Order_Date", "Product",
        "Quantity", "Unit_Price", "Total_Sales",
        "Region", "Customer_Type", "Payment_Method"
    ])

    for i in range(1, 1001):
        product = random.choice(list(products.keys()))
        quantity = random.randint(1, 5)
        price = products[product]
        total = quantity * price
        order_date = start_date + timedelta(
            days=random.randint(0, 364)
        )

        writer.writerow([
            f"ORD{i:04d}",
            order_date.strftime("%Y-%m-%d"),
            product,
            quantity,
            price,
            total,
            random.choice(regions),
            random.choice(customers),
            random.choice(payment_methods)
        ])

print("Sales dataset created successfully!")
print("Total records: 1000")
print("File: data/sales_data.csv")
