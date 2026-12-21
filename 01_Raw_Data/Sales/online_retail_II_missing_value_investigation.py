
import os
import pandas as pd

# ==========================================================
# NEXUS 360 - MISSING VALUE INVESTIGATION
# ONLINE RETAIL II | STEP 2.2
# ==========================================================

base_path = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    base_path,
    "online_retail_II.xlsx"
)

project_path = os.path.dirname(
    os.path.dirname(base_path)
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(report_folder, exist_ok=True)

excel_file = pd.ExcelFile(file_path)

all_results = []

for sheet_name in excel_file.sheet_names:

    print("\n" + "=" * 70)
    print("MISSING VALUE INVESTIGATION:", sheet_name)
    print("=" * 70)

    df = pd.read_excel(
        excel_file,
        sheet_name=sheet_name
    )

    # ------------------------------------------------------
    # 1. CUSTOMER ID INVESTIGATION
    # ------------------------------------------------------

    print("\n[1] CUSTOMER ID INVESTIGATION")

    missing_customer = df[df["Customer ID"].isna()]

    identified_customer = df[df["Customer ID"].notna()]

    print("Missing Customer ID Rows:",
          len(missing_customer))

    print("Identified Customer ID Rows:",
          len(identified_customer))

    print("Unique Invoices with Missing Customer ID:",
          missing_customer["Invoice"].nunique())

    print("Missing Customer ID - Cancellation Prefix:",
          int(
              missing_customer["Invoice"]
              .astype("string")
              .str.startswith("C", na=False)
              .sum()
          ))

    print("Missing Customer ID - Non-Cancellation:",
          int(
              (~missing_customer["Invoice"]
               .astype("string")
               .str.startswith("C", na=False)).sum()
          ))

    # ------------------------------------------------------
    # 2. DESCRIPTION INVESTIGATION
    # ------------------------------------------------------

    print("\n[2] DESCRIPTION INVESTIGATION")

    missing_description = df[df["Description"].isna()]

    print("Missing Description Rows:",
          len(missing_description))

    print("Unique StockCodes with Missing Description:",
          missing_description["StockCode"].nunique())

    # Build a mapping from known descriptions
    known_descriptions = df.dropna(
        subset=["StockCode", "Description"]
    )

    description_mapping = (
        known_descriptions
        .groupby("StockCode")["Description"]
        .nunique()
    )

    missing_codes = missing_description["StockCode"]

    unique_mapping = missing_codes.map(
        description_mapping
    ).fillna(0)

    recoverable = int((unique_mapping == 1).sum())
    ambiguous = int((unique_mapping > 1).sum())
    unavailable = int((unique_mapping == 0).sum())

    print("Rows with One Unique Known Description:",
          recoverable)

    print("Rows with Multiple Known Descriptions:",
          ambiguous)

    print("Rows with No Known Description:",
          unavailable)

    # ------------------------------------------------------
    # 3. STOCKCODE MAPPING INVESTIGATION
    # ------------------------------------------------------

    print("\n[3] STOCKCODE DESCRIPTION CONSISTENCY")

    print("StockCodes with Exactly One Description:",
          int((description_mapping == 1).sum()))

    print("StockCodes with Multiple Descriptions:",
          int((description_mapping > 1).sum()))

    # ------------------------------------------------------
    # 4. SAMPLE MISSING RECORDS
    # ------------------------------------------------------

    print("\n[4] SAMPLE MISSING CUSTOMER RECORDS")

    print(
        missing_customer[
            ["Invoice", "StockCode", "Description",
             "Quantity", "Price", "Country"]
        ].head(10).to_string(index=False)
    )

    print("\n[5] SAMPLE MISSING DESCRIPTION RECORDS")

    print(
        missing_description[
            ["Invoice", "StockCode", "Quantity",
             "Price", "Customer ID", "Country"]
        ].head(10).to_string(index=False)
    )

    # ------------------------------------------------------
    # 5. SAVE INVESTIGATION SUMMARY
    # ------------------------------------------------------

    all_results.append({
        "Worksheet": sheet_name,
        "Missing_Customer_ID": len(missing_customer),
        "Unique_Invoices_Missing_Customer": (
            missing_customer["Invoice"].nunique()
        ),
        "Missing_Customer_Cancellation_Rows": int(
            missing_customer["Invoice"]
            .astype("string")
            .str.startswith("C", na=False).sum()
        ),
        "Missing_Description": len(missing_description),
        "Recoverable_Description_Rows": recoverable,
        "Ambiguous_Description_Rows": ambiguous,
        "Unavailable_Description_Rows": unavailable
    })

summary = pd.DataFrame(all_results)

output_path = os.path.join(
    report_folder,
    "online_retail_II_missing_value_investigation.csv"
)

summary.to_csv(output_path, index=False)

print("\n" + "=" * 70)
print("FINAL MISSING VALUE INVESTIGATION SUMMARY")
print("=" * 70)

print(summary.to_string(index=False))

print("\nReport saved:", output_path)
print("ORIGINAL WORKBOOK NOT MODIFIED.")
