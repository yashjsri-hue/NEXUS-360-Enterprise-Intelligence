
import os
import pandas as pd

# --------------------------------------------------
# 1. FILE LOCATION
# --------------------------------------------------

folder_path = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder_path, "creditcard.csv")

print("=" * 65)
print("NEXUS 360 - CREDIT CARD FRAUD DATA COLLECTION AUDIT")
print("=" * 65)

# --------------------------------------------------
# 2. FILE EXISTENCE AND SIZE
# --------------------------------------------------

if not os.path.exists(file_path):
    print("ERROR: creditcard.csv not found!")
    raise SystemExit

file_size_mb = os.path.getsize(file_path) / (1024 * 1024)

print("\n[1] FILE INFORMATION")
print("File Name:", os.path.basename(file_path))
print("File Size:", round(file_size_mb, 2), "MB")

# --------------------------------------------------
# 3. LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(file_path)

print("\n[2] DATASET STRUCTURE")
print("Total Records:", df.shape[0])
print("Total Columns:", df.shape[1])

# --------------------------------------------------
# 4. COLUMN VALIDATION
# --------------------------------------------------

print("\n[3] COLUMN NAMES")
for column in df.columns:
    print("-", column)

print("\nColumn Data Types:")
print(df.dtypes)

# --------------------------------------------------
# 5. MISSING VALUE AUDIT
# --------------------------------------------------

print("\n[4] MISSING VALUE AUDIT")
missing_values = df.isnull().sum()

print(missing_values[missing_values > 0])
print("Total Missing Values:", int(missing_values.sum()))

# --------------------------------------------------
# 6. DUPLICATE RECORD AUDIT
# --------------------------------------------------

print("\n[5] DUPLICATE RECORD AUDIT")
print("Duplicate Rows:", int(df.duplicated().sum()))

# --------------------------------------------------
# 7. FRAUD CLASS DISTRIBUTION
# --------------------------------------------------

print("\n[6] FRAUD CLASS DISTRIBUTION")

class_counts = df["Class"].value_counts().sort_index()

for class_value, count in class_counts.items():
    percentage = (count / len(df)) * 100

    label = "Fraud" if class_value == 1 else "Legitimate"

    print(
        label,
        "| Records:", count,
        "| Percentage:", round(percentage, 4), "%"
    )

# --------------------------------------------------
# 8. TIME COVERAGE
# --------------------------------------------------

print("\n[7] TIME COVERAGE")
print("Minimum Time:", df["Time"].min())
print("Maximum Time:", df["Time"].max())

# --------------------------------------------------
# 9. TRANSACTION AMOUNT SUMMARY
# --------------------------------------------------

print("\n[8] TRANSACTION AMOUNT SUMMARY")
print(df["Amount"].describe())

# --------------------------------------------------
# 10. SAMPLE RECORDS
# --------------------------------------------------

print("\n[9] SAMPLE RECORDS")
print(df.head(5).to_string(index=False))

# --------------------------------------------------
# 11. AUDIT COMPLETION
# --------------------------------------------------

print("\n" + "=" * 65)
print("INITIAL COLLECTION AUDIT COMPLETED")
print("=" * 65)

print("Original CSV file has NOT been modified.")
