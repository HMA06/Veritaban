
import csv
from collections import Counter

file_path = "data/raw/Telco-Customer-Churn.csv"

with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    rows = list(reader)
    columns = reader.fieldnames

print("=" * 50)
print("CUSTOMER CHURN DATASET INSPECTION")
print("=" * 50)

print("\n1. DATASET SIZE")
print("Total Customers:", len(rows))
print("Total Columns:", len(columns))

print("\n2. COLUMN NAMES")
for column in columns:
    print("-", column)

print("\n3. MISSING VALUES")
for column in columns:
    missing = sum(
        1 for row in rows
        if row[column] is None or row[column].strip() == ""
    )
    if missing > 0:
        print(f"{column}: {missing} missing values")

print("\n4. DUPLICATE ROWS")
unique_rows = {
    tuple(row[column] for column in columns)
    for row in rows
}
print("Duplicate Rows:", len(rows) - len(unique_rows))

print("\n5. CHURN DISTRIBUTION")
if "Churn" in columns:
    churn_counts = Counter(row["Churn"].strip() for row in rows)
    for label, count in churn_counts.items():
        print(f"{label}: {count}")

print("\n6. SAMPLE CUSTOMERS")
for row in rows[:5]:
    print(row)

print("\n" + "=" * 50)
print("INSPECTION COMPLETED")
print("=" * 50)
