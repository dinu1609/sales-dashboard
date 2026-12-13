
import sqlite3

# Connect to database
conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

# Read SQL file
with open("sql/sales_analysis.sql", "r") as file:
    sql_content = file.read()

# Execute each SQL query
queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

for number, query in enumerate(queries, start=1):
    print("\nQUERY", number)
    print("-" * 40)

    cursor.execute(query)

    if cursor.description:
        columns = [col[0] for col in cursor.description]
        print(" | ".join(columns))

        for row in cursor.fetchall():
            print(" | ".join(str(value) for value in row))

conn.close()

print("\nSQL analysis completed successfully!")
