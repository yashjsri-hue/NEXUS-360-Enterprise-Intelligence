
import os
import pandas as pd

base_path = os.path.dirname(os.path.abspath(__file__))
project_path = os.path.dirname(os.path.dirname(base_path))

input_file = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Working_Files",
    "online_retail_II_deduplicated.xlsx"
)

df = pd.read_excel(
    input_file,
    sheet_name="Combined_Deduplicated"
)

print("=" * 70)
print("NEXUS 360 - EXCEPTIONAL RECORD INVESTIGATION")
print("=" * 70)

# 1. All negative-price records
print("\n[1] NEGATIVE PRICE RECORDS")

negative_price = df[df["Price"] < 0]

print(negative_price[
    ["Invoice", "StockCode", "Description",
     "Quantity", "InvoiceDate", "Price",
     "Customer ID", "Country"]
].to_string(index=False))

# 2. Positive quantity with cancellation invoice
print("\n[2] POSITIVE QUANTITY + CANCELLATION")

invoice_text = df["Invoice"].astype("string")
cancellation = invoice_text.str.startswith("C", na=False)

exception = df[
    cancellation & (df["Quantity"] > 0)
]

print(exception[
    ["Invoice", "StockCode", "Description",
     "Quantity", "InvoiceDate", "Price",
     "Customer ID", "Country"]
].to_string(index=False))

# 3. Zero-price records grouped by description
print("\n[3] ZERO PRICE - TOP 25 DESCRIPTIONS")

zero_price = df[df["Price"] == 0]

description_summary = (
    zero_price.groupby("Description", dropna=False)
    .agg(
        Records=("Invoice", "size"),
        Negative_Quantity=("Quantity",
                           lambda x: (x < 0).sum()),
        Positive_Quantity=("Quantity",
                           lambda x: (x > 0).sum())
    )
    .sort_values("Records", ascending=False)
)

print(description_summary.head(25).to_string())

# 4. Zero-price records by quantity direction
print("\n[4] ZERO PRICE QUANTITY BREAKDOWN")

print("Negative Quantity:",
      int((zero_price["Quantity"] < 0).sum()))

print("Positive Quantity:",
      int((zero_price["Quantity"] > 0).sum()))

print("Zero Quantity:",
      int((zero_price["Quantity"] == 0).sum()))

# 5. Cancellation records with positive quantity
print("\n[5] CANCELLATION POSITIVE QUANTITY COUNT")

print("Records:", len(exception))
print("Unique Invoices:", exception["Invoice"].nunique())

print("\nINVESTIGATION ONLY - NO DATA MODIFIED.")
