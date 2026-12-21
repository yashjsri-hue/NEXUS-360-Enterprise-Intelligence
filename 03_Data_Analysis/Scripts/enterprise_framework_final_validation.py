
import os
import pandas as pd

# ============================================================
# NEXUS 360 - ENTERPRISE FRAMEWORK FINAL VALIDATION
# STEP 3.1.6
# ============================================================

BASE_PATH = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

REPORT_PATH = os.path.join(
    BASE_PATH,
    "03_Data_Analysis",
    "Planning_Reports"
)

os.makedirs(REPORT_PATH, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - ENTERPRISE ANALYTICAL FRAMEWORK FINAL VALIDATION")
print("=" * 100)

# ------------------------------------------------------------
# 1. EXPECTED FRAMEWORK COMPONENTS
# ------------------------------------------------------------

expected_datasets = {
    "Online Retail II",
    "DataCo Supply Chain",
    "Credit Card Fraud",
    "Bank Marketing"
}

expected_objectives = {
    "BO01", "BO02", "BO03", "BO04", "BO05", "BO06", "BO07"
}

expected_reports = [
    # Step 3.1.1
    "enterprise_business_objectives.csv",
    "enterprise_dataset_objective_mapping.csv",
    "enterprise_analytical_scope.csv",
    "enterprise_framework_summary.csv",

    # Step 3.1.2
    "enterprise_dataset_inventory.csv",
    "enterprise_dataset_column_inventory.csv",
    "enterprise_dataset_readiness_checklist.csv",

    # Step 3.1.3
    "business_question_hypothesis_register.csv",
    "hypothesis_dataset_summary.csv",
    "hypothesis_testing_roadmap.csv",
    "hypothesis_framework_summary.csv",

    # Step 3.1.4
    "enterprise_kpi_dictionary.csv",
    "kpi_dataset_summary.csv",
    "kpi_business_objective_mapping.csv",
    "kpi_dictionary_validation.csv",
    "kpi_framework_summary.csv",

    # Step 3.1.5
    "enterprise_analytical_methods_register.csv",
    "enterprise_analytical_execution_roadmap.csv",
    "analytical_method_category_summary.csv",
    "analytical_method_dataset_summary.csv",
    "analytical_methods_validation.csv",
    "analytical_methods_framework_summary.csv"
]

# ------------------------------------------------------------
# 2. REPORT LOADING
# ------------------------------------------------------------

print("\n[1] FRAMEWORK REPORT AVAILABILITY")

available_reports = []
missing_reports = []
report_data = {}

for filename in expected_reports:

    filepath = os.path.join(REPORT_PATH, filename)

    if os.path.exists(filepath):
        available_reports.append(filename)

        try:
            report_data[filename] = pd.read_csv(
                filepath,
                encoding="utf-8-sig"
            )
            print(
                "LOADED |",
                filename,
                "| Rows:",
                len(report_data[filename]),
                "| Columns:",
                len(report_data[filename].columns)
            )

        except Exception as error:
            print("READ ERROR |", filename, "|", error)
            missing_reports.append(filename)

    else:
        missing_reports.append(filename)
        print("MISSING |", filename)

# ------------------------------------------------------------
# 3. HELPER FUNCTIONS
# ------------------------------------------------------------

checks = []

def add_check(name, condition):
    checks.append({
        "Validation_Check": name,
        "Status": "PASS" if condition else "FAIL"
    })

def get_column(df, possible_names):

    normalized = {
        str(column).strip().lower().replace(" ", "_"): column
        for column in df.columns
    }

    for name in possible_names:
        key = name.strip().lower().replace(" ", "_")

        if key in normalized:
            return normalized[key]

    return None

def get_values(df, possible_names):

    column = get_column(df, possible_names)

    if column is None:
        return set()

    return set(
        df[column]
        .dropna()
        .astype(str)
        .str.strip()
        .tolist()
    )

def get_unique_count(df, possible_names):

    column = get_column(df, possible_names)

    if column is None:
        return None

    return df[column].nunique()

# ------------------------------------------------------------
# 4. REPORT AVAILABILITY VALIDATION
# ------------------------------------------------------------

add_check(
    "All 22 planning reports are available and readable",
    len(report_data) == len(expected_reports)
)

add_check(
    "No missing or unreadable planning reports",
    len(missing_reports) == 0
)

# ------------------------------------------------------------
# 5. LOAD CORE REGISTERS
# ------------------------------------------------------------

objectives = report_data.get(
    "enterprise_business_objectives.csv"
)

dataset_inventory = report_data.get(
    "enterprise_dataset_inventory.csv"
)

dataset_mapping = report_data.get(
    "enterprise_dataset_objective_mapping.csv"
)

questions = report_data.get(
    "business_question_hypothesis_register.csv"
)

kpis = report_data.get(
    "enterprise_kpi_dictionary.csv"
)

methods = report_data.get(
    "enterprise_analytical_methods_register.csv"
)

execution = report_data.get(
    "enterprise_analytical_execution_roadmap.csv"
)

# ------------------------------------------------------------
# 6. BUSINESS OBJECTIVE VALIDATION
# ------------------------------------------------------------

print("\n[2] BUSINESS OBJECTIVE VALIDATION")

objective_ids = set()
objective_count = None

if objectives is not None:

    objective_id_column = get_column(
        objectives,
        ["Business_Objective_ID", "Objective_ID", "BO_ID"]
    )

    if objective_id_column is not None:
        objective_ids = get_values(
            objectives,
            [objective_id_column]
        )
        objective_count = objectives[objective_id_column].nunique()

print("Expected objectives:", len(expected_objectives))
print("Actual unique objectives:", objective_count)
print("Objective IDs found:", sorted(objective_ids))

add_check(
    "Seven business objectives are registered",
    objective_count == 7
)

add_check(
    "All expected objective IDs BO01 to BO07 are present",
    objective_ids == expected_objectives
)

# ------------------------------------------------------------
# 7. DATASET INVENTORY VALIDATION
# ------------------------------------------------------------

print("\n[3] DATASET INVENTORY VALIDATION")

inventory_datasets = set()

if dataset_inventory is not None:

    inventory_datasets = get_values(
        dataset_inventory,
        ["Dataset", "Dataset_Name"]
    )

print("Expected datasets:", len(expected_datasets))
print("Actual datasets:", len(inventory_datasets))
print("Dataset names:", sorted(inventory_datasets))

add_check(
    "Four expected datasets are present in inventory",
    inventory_datasets == expected_datasets
)

add_check(
    "Dataset inventory contains four records",
    dataset_inventory is not None
    and len(dataset_inventory) == 4
)

# ------------------------------------------------------------
# 8. BUSINESS QUESTION VALIDATION
# ------------------------------------------------------------

print("\n[4] BUSINESS QUESTION AND HYPOTHESIS VALIDATION")

question_count = None
question_id_count = None
question_datasets = set()
question_objectives = set()

if questions is not None:

    question_count = len(questions)

    question_id_count = get_unique_count(
        questions,
        ["Question_ID", "Business_Question_ID", "BQ_ID"]
    )

    question_datasets = get_values(
        questions,
        ["Dataset", "Dataset_Name"]
    )

    question_objectives = get_values(
        questions,
        ["Business_Objective_ID", "Objective_ID", "BO_ID"]
    )

print("Business questions:", question_count)
print("Unique question IDs:", question_id_count)
print("Datasets covered:", len(question_datasets))
print("Objectives referenced:", len(question_objectives))

add_check(
    "Exactly 27 business questions are registered",
    question_count == 27
)

add_check(
    "All 27 business question IDs are unique",
    question_id_count == 27
)

add_check(
    "Business questions cover all four datasets",
    question_datasets == expected_datasets
)

add_check(
    "Business questions reference only valid objectives",
    question_objectives.issubset(expected_objectives)
    and len(question_objectives) > 0
)

# ------------------------------------------------------------
# 9. KPI DICTIONARY VALIDATION
# ------------------------------------------------------------

print("\n[5] KPI DICTIONARY VALIDATION")

kpi_count = None
kpi_id_count = None
kpi_datasets = set()
kpi_objectives = set()

if kpis is not None:

    kpi_count = len(kpis)

    kpi_id_count = get_unique_count(
        kpis,
        ["KPI_ID", "KPI_Code"]
    )

    kpi_datasets = get_values(
        kpis,
        ["Dataset", "Dataset_Name"]
    )

    kpi_objectives = get_values(
        kpis,
        ["Business_Objective_ID", "Objective_ID", "BO_ID"]
    )

print("Total KPIs:", kpi_count)
print("Unique KPI IDs:", kpi_id_count)
print("Datasets covered:", len(kpi_datasets))
print("Objectives covered:", len(kpi_objectives))

add_check(
    "Exactly 50 KPIs are registered",
    kpi_count == 50
)

add_check(
    "All 50 KPI IDs are unique",
    kpi_id_count == 50
)

add_check(
    "KPI dictionary covers all four datasets",
    kpi_datasets == expected_datasets
)

add_check(
    "KPI dictionary covers all seven business objectives",
    kpi_objectives == expected_objectives
)

# ------------------------------------------------------------
# 10. ANALYTICAL METHODS VALIDATION
# ------------------------------------------------------------

print("\n[6] ANALYTICAL METHODS VALIDATION")

method_count = None
method_id_count = None
method_datasets = set()

if methods is not None:

    method_count = len(methods)

    method_id_count = get_unique_count(
        methods,
        ["Method_ID", "Analytical_Method_ID"]
    )

    method_datasets = get_values(
        methods,
        ["Dataset", "Dataset_Name"]
    )

print("Analytical methods:", method_count)
print("Unique method IDs:", method_id_count)
print("Datasets covered:", len(method_datasets))

add_check(
    "Exactly 20 analytical methods are registered",
    method_count == 20
)

add_check(
    "All 20 analytical method IDs are unique",
    method_id_count == 20
)

add_check(
    "Analytical methods cover all four datasets",
    method_datasets == expected_datasets
)

# ------------------------------------------------------------
# 11. EXECUTION ROADMAP VALIDATION
# ------------------------------------------------------------

print("\n[7] EXECUTION ROADMAP VALIDATION")

execution_count = None
execution_id_count = None
execution_orders_valid = False

if execution is not None:

    execution_count = len(execution)

    execution_id_count = get_unique_count(
        execution,
        ["Execution_ID", "Roadmap_ID"]
    )

    order_column = get_column(
        execution,
        ["Execution_Order", "Order"]
    )

    if order_column is not None:

        actual_order = sorted(
            pd.to_numeric(
                execution[order_column],
                errors="coerce"
            ).dropna().astype(int).tolist()
        )

        execution_orders_valid = (
            actual_order == list(range(1, 12))
        )

print("Execution phases:", execution_count)
print("Unique execution IDs:", execution_id_count)
print("Execution order valid:", execution_orders_valid)

add_check(
    "Exactly 11 execution phases are registered",
    execution_count == 11
)

add_check(
    "All execution phase IDs are unique",
    execution_id_count == 11
)

add_check(
    "Execution sequence runs correctly from 1 to 11",
    execution_orders_valid
)

# ------------------------------------------------------------
# 12. CROSS-FRAMEWORK CONSISTENCY
# ------------------------------------------------------------

print("\n[8] CROSS-FRAMEWORK CONSISTENCY")

add_check(
    "Question datasets are consistent with dataset inventory",
    question_datasets == inventory_datasets
)

add_check(
    "KPI datasets are consistent with dataset inventory",
    kpi_datasets == inventory_datasets
)

add_check(
    "Analytical method datasets are consistent with inventory",
    method_datasets == inventory_datasets
)

add_check(
    "Question and KPI objective references are valid",
    question_objectives.issubset(expected_objectives)
    and kpi_objectives.issubset(expected_objectives)
)

# ------------------------------------------------------------
# 13. VALIDATION REPORT
# ------------------------------------------------------------

validation_df = pd.DataFrame(checks)

passed_count = (
    validation_df["Status"] == "PASS"
).sum()

failed_count = (
    validation_df["Status"] == "FAIL"
).sum()

total_checks = len(validation_df)

print("\n[9] FINAL VALIDATION CHECKLIST")

for _, row in validation_df.iterrows():

    print(
        row["Status"],
        "|",
        row["Validation_Check"]
    )

# ------------------------------------------------------------
# 14. FRAMEWORK SUMMARY
# ------------------------------------------------------------

summary_df = pd.DataFrame([{

    "Business_Objectives": objective_count or 0,
    "Datasets": len(inventory_datasets),
    "Business_Questions": question_count or 0,
    "KPIs": kpi_count or 0,
    "Analytical_Methods": method_count or 0,
    "Execution_Phases": execution_count or 0,
    "Planning_Reports_Expected": len(expected_reports),
    "Planning_Reports_Loaded": len(report_data),
    "Validation_Passed": int(passed_count),
    "Validation_Failed": int(failed_count),
    "Total_Validation_Checks": total_checks,
    "Overall_Status": (
        "PASS" if failed_count == 0 else "FAIL"
    )

}])

# ------------------------------------------------------------
# 15. DATASET COVERAGE SUMMARY
# ------------------------------------------------------------

coverage_rows = []

for dataset in sorted(expected_datasets):

    coverage_rows.append({

        "Dataset": dataset,

        "In_Inventory": dataset in inventory_datasets,

        "Business_Questions": (
            dataset in question_datasets
        ),

        "KPI_Coverage": (
            dataset in kpi_datasets
        ),

        "Analytical_Methods": (
            dataset in method_datasets
        )

    })

coverage_df = pd.DataFrame(coverage_rows)

# ------------------------------------------------------------
# 16. OBJECTIVE COVERAGE SUMMARY
# ------------------------------------------------------------

objective_coverage_rows = []

for objective in sorted(expected_objectives):

    objective_coverage_rows.append({

        "Business_Objective_ID": objective,

        "In_Objective_Register": (
            objective in objective_ids
        ),

        "In_Business_Questions": (
            objective in question_objectives
        ),

        "In_KPI_Dictionary": (
            objective in kpi_objectives
        )

    })

objective_coverage_df = pd.DataFrame(
    objective_coverage_rows
)

# ------------------------------------------------------------
# 17. FINAL REPORT EXPORT
# ------------------------------------------------------------

validation_df.to_csv(
    os.path.join(
        REPORT_PATH,
        "enterprise_framework_final_validation.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

summary_df.to_csv(
    os.path.join(
        REPORT_PATH,
        "enterprise_framework_final_summary.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

coverage_df.to_csv(
    os.path.join(
        REPORT_PATH,
        "enterprise_framework_dataset_coverage.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

objective_coverage_df.to_csv(
    os.path.join(
        REPORT_PATH,
        "enterprise_framework_objective_coverage.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# 18. FINAL RESULT
# ------------------------------------------------------------

print("\n[10] FINAL FRAMEWORK SUMMARY")

print(summary_df.to_string(index=False))

print("\n[11] DATASET COVERAGE")
print(coverage_df.to_string(index=False))

print("\n[12] OBJECTIVE COVERAGE")
print(objective_coverage_df.to_string(index=False))

print("\n[13] FINAL REPORT EXPORT")

final_reports = [
    "enterprise_framework_final_validation.csv",
    "enterprise_framework_final_summary.csv",
    "enterprise_framework_dataset_coverage.csv",
    "enterprise_framework_objective_coverage.csv"
]

for number, filename in enumerate(final_reports, start=1):
    print(str(number) + ".", filename)

print("\nOutput folder:")
print(REPORT_PATH)

print("\nValidation passed:", passed_count, "/", total_checks)
print("Validation failed:", failed_count)

if failed_count == 0:

    print("\n" + "=" * 100)
    print("STEP 3.1.6 ENTERPRISE FRAMEWORK VALIDATION COMPLETED")
    print("ALL FRAMEWORK VALIDATION CHECKS PASSED")
    print("=" * 100)

else:

    print("\n" + "=" * 100)
    print("FRAMEWORK VALIDATION FAILED")
    print("REVIEW FAILED CHECKS BEFORE PROCEEDING")
    print("=" * 100)
