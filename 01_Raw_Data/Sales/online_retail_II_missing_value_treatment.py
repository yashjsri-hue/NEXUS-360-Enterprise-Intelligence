
import os
import pandas as pd

# --------------------------------------------------
# PATHS
# --------------------------------------------------

base_path = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(base_path, "online_retail_II.xlsx")

project_path = os.path.dirname(os.path.dirname(base_path))

output_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Working_Files"
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(output_folder, exist_ok=True)
os.makedirs(report_folder, exist_ok=True)

output_file = os.path.join(
    output_folder,
    "online_retail_II_missing_treated.xlsx"
)

all_results = []

# --------------------------------------------------
# PROCESS BOTH WORKSHEETS
# --------------------------------------------------

excel_file = pd.ExcelFile(file_path)

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

    for sheet_name in excel_file.sheet_names:

        print("\n" + "=" * 65)
        print("MISSING VALUE TREATMENT:", sheet_name)
        print("=" * 65)

        df = pd.read_excel(excel_file, sheet_name=sheet_name)

        original_rows = len(df)

        # 1. CUSTOMER ID MISSING FLAG

        df["Customer_ID_Missing_Flag"] = (
            df["Customer ID"].isna().astype(int)
        )

        # 2. BUILD A TRUSTED DESCRIPTION MAPPING

        known = df.dropna(
            subset=["StockCode", "Description"]
        ).copy()

        description_counts = (
            known.groupby("StockCode")["Description"]
            .nunique()
        )

        unique_codes = description_counts[
            description_counts == 1
        ].index

        unique_mapping = (
            known[known["StockCode"].isin(unique_codes)]
            .drop_duplicates(subset=["StockCode"])
            .set_index("StockCode")["Description"]
        )

        # 3. CLASSIFY MISSING DESCRIPTIONS

        missing_description = df["Description"].isna()

        mapping_count = (
            df["StockCode"]
            .map(description_counts)
            .fillna(0)
        )

        df["Description_Recovery_Status"] = "Existing"

        df.loc[
            missing_description & (mapping_count == 1),
            "Description_Recovery_Status"
        ] = "Recovered_Unique_StockCode"

        df.loc[
            missing_description & (mapping_count > 1),
            "Description_Recovery_Status"
        ] = "Ambiguous_StockCode"

        df.loc[
            missing_description & (mapping_count == 0),
            "Description_Recovery_Status"
        ] = "No_Known_Description"

        # 4. RECOVER ONLY UNIQUE MAPPINGS

        recoverable_mask = (
            missing_description & (mapping_count == 1)
        )

        df.loc[recoverable_mask, "Description"] = (
            df.loc[recoverable_mask, "StockCode"]
            .map(unique_mapping)
        )

        # 5. VALIDATION

        recovered = int(recoverable_mask.sum())

        remaining_missing_customer = int(
            df["Customer ID"].isna().sum()
        )

        remaining_missing_description = int(
            df["Description"].isna().sum()
        )

        print("Original Rows:", original_rows)
        print("Customer IDs Missing:", remaining_missing_customer)
        print("Customer ID Missing Flags:",
              int(df["Customer_ID_Missing_Flag"].sum()))
        print("Descriptions Recovered:", recovered)
        print("Descriptions Still Missing:",
              remaining_missing_description)

        print("Ambiguous Descriptions:",
              int((df["Description_Recovery_Status"] ==
                   "Ambiguous_StockCode").sum()))

        print("Unavailable Descriptions:",
              int((df["Description_Recovery_Status"] ==
                   "No_Known_Description").sum()))

        print("Rows Preserved:", len(df))

        # SAVE INTERMEDIATE WORKSHEET

        df.to_excel(writer, sheet_name=sheet_name, index=False)

        all_results.append({
            "Worksheet": sheet_name,
            "Original_Rows": original_rows,
            "Rows_After_Treatment": len(df),
            "Customer_ID_Missing": remaining_missing_customer,
            "Descriptions_Recovered": recovered,
            "Descriptions_Still_Missing": remaining_missing_description,
            "Ambiguous_Descriptions": int(
                (df["Description_Recovery_Status"] ==
                 "Ambiguous_StockCode").sum()
            ),
            "Unavailable_Descriptions": int(
                (df["Description_Recovery_Status"] ==
                 "No_Known_Description").sum()
            )
        })

# --------------------------------------------------
# SAVE TREATMENT REPORT
# --------------------------------------------------

summary = pd.DataFrame(all_results)

report_path = os.path.join(
    report_folder,
    "online_retail_II_missing_value_treatment_summary.csv"
)

summary.to_csv(report_path, index=False)

print("\n" + "=" * 65)
print("FINAL TREATMENT SUMMARY")
print("=" * 65)

print(summary.to_string(index=False))

print("\nTreated workbook saved:", output_file)
print("Treatment report saved:", report_path)
print("Original workbook NOT modified.")
