
import os
import pandas as pd

# ==================================================
# NEXUS 360 - UCI BANK MARKETING COLLECTION AUDIT
# ==================================================

folder_path = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder_path, "bank-full.csv")

print("=" * 65)
print("NEXUS 360 - BANK MARKETING DATA COLLECTION AUDIT")
print("=" * 65)

# 1. FILE INFORMATION

if not os.path.exists(file_path):
    print("ERROR: bank-full.csv not found!")
    raise SystemExit

file_size_mb = os.path.getsize(file_path) / (1024 * 1024)

print("\n[1] FILE INFORMATION")
print("File Name:", os.path.basename(file_path))
print("File Size:", round(file_size_mb, 2), "MB")

# IMPORTANT: UCI bank-full.csv uses semicolon delimiter
df = pd.read_csv(file_path, sep=";")

# 2. DATASET STRUCTURE

print("\n[2] DATASET STRUCTURE")
print("Total Records:", df.shape[0])
print("Total Columns:", df.shape[1])

# 3. COLUMN VALIDATION

print("\n[3] COLUMN NAMES")
for column in df.columns:
    print("-", column)

print("\nColumn Data Types:")
print(df.dtypes)

# 4. MISSING VALUE AUDIT

print("\n[4] MISSING VALUE AUDIT")

missing_values = df.isnull().sum()

print(missing_values[missing_values > 0])
print("Total Missing Values:", int(missing_values.sum()))

# 5. DUPLICATE RECORD AUDIT

print("\n[5] DUPLICATE RECORD AUDIT")
print("Duplicate Rows:", int(df.duplicated().sum()))

# 6. TARGET DISTRIBUTION

print("\n[6] TARGET DISTRIBUTION")

target_counts = df["y"].value_counts()

for target, count in target_counts.items():
    percentage = (count / len(df)) * 100

    print(
        target,
        "| Records:", count,
        "| Percentage:", round(percentage, 2), "%"
    )

# 7. NUMERICAL DATA SUMMARY

print("\n[7] NUMERICAL DATA SUMMARY")
print(df.describe().to_string())

# 8. CATEGORICAL DATA SUMMARY

print("\n[8] CATEGORICAL DATA SUMMARY")

categorical_columns = df.select_dtypes(
    include=["object"]
).columns

for column in categorical_columns:
    print(
        column,
        "| Unique Values:",
        df[column].nunique()
    )

# 9. SAMPLE RECORDS

print("\n[9] SAMPLE RECORDS")
print(df.head(5).to_string(index=False))

# 10. AUDIT COMPLETION

print("\n" + "=" * 65)
print("INITIAL COLLECTION AUDIT COMPLETED")
print("Original CSV file has NOT been modified.")
print("=" * 65)
