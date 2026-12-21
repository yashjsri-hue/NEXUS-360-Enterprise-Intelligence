
import os
import pandas as pd

ROOT = r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"

OUTPUT_DIR = os.path.join(
    ROOT, "03_Data_Analysis", "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 105)
print("NEXUS 360 - DATACO PROFIT KPI FINAL DECISION")
print("=" * 105)

decision = pd.DataFrame([
    {
        "KPI": "Total Recorded Order-Item Benefit/Profit",
        "Source_Column": "Benefit per order",
        "Calculation": "SUM(Benefit per order) across transaction rows",
        "Value": 3966902.9740503575,
        "Status": "APPROVED WITH QUALIFICATION",
        "Qualification": (
            "Source-recorded row-level total. The source field name "
            "does not establish that the value is one amount per order. "
            "The field varies across item lines within multi-line orders."
        )
    },
    {
        "KPI": "Reconstructed Item Profit Proxy",
        "Source_Column": "Order Item Total and Order Item Profit Ratio",
        "Calculation": "SUM(Order Item Total * Order Item Profit Ratio)",
        "Value": 3973342.547234878,
        "Status": "NOT APPROVED",
        "Qualification": (
            "Rounded profit ratio does not reproduce source profit "
            "on 65,390 transaction rows within 0.01."
        )
    },
    {
        "KPI": "Consistent-Order-Only Profit",
        "Source_Column": "Benefit per order",
        "Calculation": (
            "Sum of profit values for orders with one unique "
            "row-level profit value"
        ),
        "Value": 545163.45,
        "Status": "REJECTED AS OVERALL KPI",
        "Qualification": (
            "Excludes 45,902 multi-line orders and is not a complete "
            "representation of the dataset."
        )
    }
])

print("\n[1] FINAL KPI DECISIONS")
print(decision.to_string(index=False))

# ============================================================
# VALIDATION EVIDENCE
# ============================================================

evidence = pd.DataFrame([
    ["Dataset transaction rows", 180519, "PASS"],
    ["Unique orders", 65752, "PASS"],
    ["Unique Order Item IDs", 180519, "PASS"],
    ["Profit and Benefit exact row equality", 180519, "PASS"],
    ["Orders with one consistent profit value", 19850, "OBSERVATION"],
    ["Orders with varying profit values", 45902, "OBSERVATION"],
    ["Reverse ratio matches stored ratio after 2-decimal rounding", 172943, "STRONG SUPPORT"],
    ["Reverse ratio mismatches", 7576, "REVIEW"],
    ["Item profit proxy matching rows within 0.01", 115129, "PARTIAL"],
    ["Item profit proxy mismatching rows", 65390, "REVIEW"]
], columns=["Validation", "Result", "Assessment"])

print("\n[2] VALIDATION EVIDENCE")
print(evidence.to_string(index=False))

# ============================================================
# BUSINESS INTERPRETATION
# ============================================================

interpretation = pd.DataFrame([
    {
        "Area": "Profit reporting",
        "Decision": (
            "Use the source-recorded sum of Benefit per order, "
            "with an explicit row-level measure label."
        )
    },
    {
        "Area": "Order-level aggregation",
        "Decision": (
            "Do not assume one profit value per Order Id. "
            "Multiple item lines contain different values."
        )
    },
    {
        "Area": "Profit ratio",
        "Decision": (
            "Treat Order Item Profit Ratio as a rounded ratio. "
            "Do not use it to reconstruct the source profit total."
        )
    },
    {
        "Area": "Data quality",
        "Decision": (
            "Retain the source values. No profit values should be "
            "overwritten or imputed based on the proxy."
        )
    },
    {
        "Area": "Reporting limitation",
        "Decision": (
            "The exact source-generation formula and business meaning "
            "of Benefit per order remain subject to source documentation."
        )
    }
])

print("\n[3] BUSINESS INTERPRETATION")
print(interpretation.to_string(index=False))

# ============================================================
# EXPORT
# ============================================================

files = {
    "dataco_profit_kpi_final_decision.csv": decision,
    "dataco_profit_kpi_validation_evidence.csv": evidence,
    "dataco_profit_kpi_business_interpretation.csv": interpretation
}

print("\n[4] REPORT EXPORT")

for filename, report in files.items():
    path = os.path.join(OUTPUT_DIR, filename)
    report.to_csv(path, index=False, encoding="utf-8-sig")
    print("Exported:", filename)

print("\n" + "=" * 105)
print("DATACO PROFIT KPI DECISION DOCUMENTED")
print("Approved measure: Total Recorded Order-Item Benefit/Profit")
print("Source-recorded total: 3,966,902.97")
print("Qualification retained: YES")
print("Source dataset modified: NO")
print("Reports generated:", len(files))
print("=" * 105)
