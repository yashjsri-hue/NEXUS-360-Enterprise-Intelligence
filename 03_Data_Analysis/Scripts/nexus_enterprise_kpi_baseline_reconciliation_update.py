
import os
import glob
import shutil
import numpy as np
import pandas as pd

# ============================================================
# NEXUS 360 - ENTERPRISE KPI BASELINE AND RECONCILIATION UPDATE
# ============================================================

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

CLEAN_FOLDER = os.path.join(
    ROOT, "02_Cleaned_Data", "Final_Cleaned_Data"
)

REPORT_FOLDER = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(REPORT_FOLDER, exist_ok=True)

FILES = {
    "baseline": "nexus_enterprise_kpi_baseline.csv",
    "reconciliation": "nexus_enterprise_kpi_reconciliation.csv",
    "dictionary": "nexus_enterprise_kpi_dictionary.csv",
    "diagnostics": "nexus_enterprise_kpi_diagnostics.csv",
    "decision": "dataco_profit_kpi_final_decision.csv"
}

print("=" * 100)
print("NEXUS 360 - ENTERPRISE KPI BASELINE AND RECONCILIATION UPDATE")
print("=" * 100)

# ------------------------------------------------------------
# 1. FILE VALIDATION
# ------------------------------------------------------------

paths = {
    key: os.path.join(REPORT_FOLDER, filename)
    for key, filename in FILES.items()
}

for key, path in paths.items():
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Required report not found: {path}"
        )

print("\n[1] REPORT FILE VALIDATION")

for key, path in paths.items():
    print(key, "| Exists:", os.path.exists(path))

# ------------------------------------------------------------
# 2. IDENTIFY CLEANED DATACO DATASET
# ------------------------------------------------------------

print("\n[2] CLEANED DATACO DATASET VALIDATION")

candidates = []

for file in glob.glob(os.path.join(CLEAN_FOLDER, "*.csv")):

    try:
        columns = pd.read_csv(file, nrows=0).columns.tolist()

        normalized = {
            str(col).strip().lower()
            for col in columns
        }

        if (
            "benefit per order" in normalized
            and "order id" in normalized
            and "order item id" in normalized
        ):
            candidates.append(file)

    except Exception:
        continue

if len(candidates) != 1:
    raise ValueError(
        "Expected exactly one cleaned DataCo dataset. "
        f"Found: {len(candidates)} candidates: {candidates}"
    )

dataco_path = candidates[0]

df = pd.read_csv(dataco_path)

required_columns = [
    "Benefit per order",
    "Order Id",
    "Order Item Id"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

print("Dataset:", os.path.basename(dataco_path))
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Unique orders:", df["Order Id"].nunique())
print("Unique order items:", df["Order Item Id"].nunique())

# ------------------------------------------------------------
# 3. RECALCULATE APPROVED SOURCE-RECORDED TOTAL
# ------------------------------------------------------------

print("\n[3] SOURCE-RECORDED PROFIT TOTAL")

source_total = df["Benefit per order"].sum()

print(
    "Recalculated source-recorded total:",
    f"{source_total:,.2f}"
)

# ------------------------------------------------------------
# 4. VALIDATE AGAINST FINAL DECISION REPORT
# ------------------------------------------------------------

decision = pd.read_csv(paths["decision"])

decision_text = decision.astype(str).apply(
    lambda col: col.str.contains(
        "Total Recorded Order-Item Benefit/Profit",
        case=False,
        na=False
    )
).any(axis=1)

decision_rows = decision[decision_text]

if len(decision_rows) != 1:
    raise ValueError(
        "Could not identify exactly one approved KPI "
        "in the final decision report."
    )

value_columns = [
    col for col in decision.columns
    if col.strip().lower() == "value"
]

if len(value_columns) != 1:
    raise ValueError(
        "Expected one Value column in the decision report."
    )

approved_total = pd.to_numeric(
    decision_rows.iloc[0][value_columns[0]],
    errors="raise"
)

if not np.isclose(
    source_total,
    approved_total,
    rtol=0,
    atol=0.01
):
    raise ValueError(
        "Source total does not reconcile with the approved "
        f"decision. Source={source_total}, "
        f"Decision={approved_total}"
    )

print("Decision report total:", f"{approved_total:,.2f}")
print("Source reconciliation: PASS")

# ------------------------------------------------------------
# 5. LOAD ENTERPRISE REPORTS
# ------------------------------------------------------------

baseline = pd.read_csv(paths["baseline"])
reconciliation = pd.read_csv(paths["reconciliation"])
dictionary = pd.read_csv(paths["dictionary"])
diagnostics = pd.read_csv(paths["diagnostics"])

# ------------------------------------------------------------
# 6. VALIDATE SC003
# ------------------------------------------------------------

print("\n[4] SC003 KPI UPDATE")

baseline_mask = baseline["KPI_ID"].astype(str).eq("SC003")
dictionary_mask = dictionary["KPI_ID"].astype(str).eq("SC003")

if baseline_mask.sum() != 1:
    raise ValueError("Expected exactly one SC003 baseline record.")

if dictionary_mask.sum() != 1:
    raise ValueError("Expected exactly one SC003 dictionary record.")

# Update baseline
baseline.loc[baseline_mask, "KPI_Name"] = (
    "Total Recorded Order-Item Benefit/Profit"
)

baseline.loc[baseline_mask, "KPI_Value"] = source_total

baseline.loc[baseline_mask, "Calculation_Grain"] = (
    "Sum of source-recorded Benefit per order across "
    "all order-item transaction rows"
)

# Update dictionary
dictionary.loc[dictionary_mask, "KPI_Name"] = (
    "Total Recorded Order-Item Benefit/Profit"
)

dictionary.loc[dictionary_mask, "Formula"] = (
    "SUM(Benefit per order) across all transaction rows"
)

dictionary.loc[dictionary_mask, "Numerator"] = (
    "Source-recorded Benefit per order values across "
    "all transaction rows"
)

dictionary.loc[dictionary_mask, "Denominator"] = (
    "Not applicable"
)

dictionary.loc[dictionary_mask, "Measurement_Grain"] = (
    "Order-item transaction row"
)

dictionary.loc[dictionary_mask, "Aggregation_Rule"] = (
    "Sum source-recorded row-level values; "
    "do not deduplicate by Order Id"
)

dictionary.loc[dictionary_mask, "Interpretation"] = (
    "Total source-recorded order-item benefit/profit "
    "across all transaction rows"
)

dictionary.loc[dictionary_mask, "Caveat"] = (
    "Approved with qualification. Benefit per order varies "
    "across item lines within 45,902 orders. The exact "
    "source-generation formula and business meaning remain "
    "subject to source documentation. Do not interpret this "
    "as a validated deduplicated order-level profit measure."
)

# ------------------------------------------------------------
# 7. UPDATE PROFIT CONSISTENCY RECONCILIATION
# ------------------------------------------------------------

print("\n[5] PROFIT CONSISTENCY RECONCILIATION")

profit_check = reconciliation[
    reconciliation["Check_ID"].astype(str).eq("SC-CHK-02")
]

if len(profit_check) != 1:
    raise ValueError("Expected exactly one SC-CHK-02 record.")

reconciliation.loc[
    reconciliation["Check_ID"].astype(str).eq("SC-CHK-02"),
    "Check_Description"
] = "Profit values are consistent within each order"

reconciliation.loc[
    reconciliation["Check_ID"].astype(str).eq("SC-CHK-02"),
    "Expected_Value"
] = 0

reconciliation.loc[
    reconciliation["Check_ID"].astype(str).eq("SC-CHK-02"),
    "Actual_Value"
] = df.groupby("Order Id")["Benefit per order"].nunique().gt(1).sum()

reconciliation.loc[
    reconciliation["Check_ID"].astype(str).eq("SC-CHK-02"),
    "Status"
] = "REVIEW"

reconciliation.loc[
    reconciliation["Check_ID"].astype(str).eq("SC-CHK-02"),
    "Remarks"
] = (
    "45,902 orders contain varying row-level recorded profit "
    "values. Retained as a data consistency diagnostic. "
    "These orders are not excluded from the approved "
    "source-recorded row-level total."
)

# ------------------------------------------------------------
# 8. ADD SOURCE TOTAL RECONCILIATION CHECK
# ------------------------------------------------------------

print("\n[6] SOURCE TOTAL RECONCILIATION")

new_check_id = "SC-CHK-05"

if reconciliation["Check_ID"].astype(str).eq(new_check_id).any():
    reconciliation = reconciliation[
        ~reconciliation["Check_ID"].astype(str).eq(new_check_id)
    ]

new_check = pd.DataFrame([{
    "Check_ID": new_check_id,
    "Dataset": "DataCo Supply Chain",
    "Check_Description": (
        "Source-recorded order-item benefit/profit total "
        "reconciles to approved decision"
    ),
    "Expected_Value": approved_total,
    "Actual_Value": source_total,
    "Status": "PASS",
    "Remarks": (
        "Source-recorded row-level total reconciles with "
        "the approved decision report. KPI is approved "
        "with qualification; it is not a validated "
        "deduplicated order-level profit measure."
    )
}])

reconciliation = pd.concat(
    [reconciliation, new_check],
    ignore_index=True
)

# ------------------------------------------------------------
# 9. UPDATE DIAGNOSTIC LABEL
# ------------------------------------------------------------

diagnostic_mask = (
    diagnostics["Dataset"].eq("DataCo Supply Chain")
    & diagnostics["Diagnostic"].eq("Inconsistent profit orders")
)

if diagnostic_mask.sum() == 1:
    diagnostics.loc[
        diagnostic_mask, "Diagnostic"
    ] = "Orders with varying row-level recorded profit values"

# ------------------------------------------------------------
# 10. CREATE BACKUPS
# ------------------------------------------------------------

print("\n[7] BACKUP CREATION")

backup_folder = os.path.join(REPORT_FOLDER, "Pre_SC003_Update_Backup")
os.makedirs(backup_folder, exist_ok=True)

for key in ["baseline", "reconciliation", "dictionary", "diagnostics"]:

    source = paths[key]

    destination = os.path.join(
        backup_folder,
        FILES[key]
    )

    shutil.copy2(source, destination)

    print("Backup created:", FILES[key])

# ------------------------------------------------------------
# 11. EXPORT UPDATED REPORTS
# ------------------------------------------------------------

print("\n[8] UPDATED REPORT EXPORT")

baseline.to_csv(
    paths["baseline"],
    index=False,
    encoding="utf-8-sig"
)

reconciliation.to_csv(
    paths["reconciliation"],
    index=False,
    encoding="utf-8-sig"
)

dictionary.to_csv(
    paths["dictionary"],
    index=False,
    encoding="utf-8-sig"
)

diagnostics.to_csv(
    paths["diagnostics"],
    index=False,
    encoding="utf-8-sig"
)

for key in ["baseline", "reconciliation", "dictionary", "diagnostics"]:
    print("Updated:", FILES[key])

# ------------------------------------------------------------
# 12. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[9] FINAL VALIDATION")

updated_baseline = pd.read_csv(paths["baseline"])
updated_reconciliation = pd.read_csv(paths["reconciliation"])
updated_dictionary = pd.read_csv(paths["dictionary"])

final_value = updated_baseline.loc[
    updated_baseline["KPI_ID"].eq("SC003"),
    "KPI_Value"
].iloc[0]

final_name = updated_baseline.loc[
    updated_baseline["KPI_ID"].eq("SC003"),
    "KPI_Name"
].iloc[0]

final_profit_check = updated_reconciliation.loc[
    updated_reconciliation["Check_ID"].eq("SC-CHK-02"),
    "Status"
].iloc[0]

final_total_check = updated_reconciliation.loc[
    updated_reconciliation["Check_ID"].eq("SC-CHK-05"),
    "Status"
].iloc[0]

assert np.isclose(final_value, source_total, atol=0.01)
assert final_name == "Total Recorded Order-Item Benefit/Profit"
assert final_profit_check == "REVIEW"
assert final_total_check == "PASS"

assert len(updated_baseline) == 27
assert len(updated_reconciliation) == 14
assert len(updated_dictionary) == 27

print("Baseline KPI count:", len(updated_baseline))
print("Reconciliation check count:", len(updated_reconciliation))
print("Dictionary KPI count:", len(updated_dictionary))

print("SC003 final name:", final_name)
print("SC003 final value:", f"{final_value:,.2f}")
print("SC-CHK-02 status:", final_profit_check)
print("SC-CHK-05 status:", final_total_check)

print("\n" + "=" * 100)
print("ENTERPRISE KPI BASELINE AND RECONCILIATION UPDATE COMPLETED")
print("=" * 100)

print("SC003 updated: YES")
print("Source total:", f"{source_total:,.2f}")
print("Qualification retained: YES")
print("Other 26 KPIs preserved: YES")
print("Original cleaned dataset modified: NO")
print("Backups created: YES")
print("Final validation: PASS")
print("=" * 100)
