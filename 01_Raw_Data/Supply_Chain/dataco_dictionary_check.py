
import os
import pandas as pd

folder = os.path.dirname(os.path.abspath(__file__))

data = pd.read_csv(
    os.path.join(folder, "DataCoSupplyChainDataset.csv"),
    encoding="latin1",
    nrows=0
)

dictionary = pd.read_csv(
    os.path.join(folder, "DescriptionDataCoSupplyChain.csv"),
    encoding="latin1"
)

data_columns = set(data.columns)
dictionary_fields = set(dictionary["FIELDS"].dropna().astype(str).str.strip())

print("DATASET COLUMNS:", len(data_columns))
print("DICTIONARY FIELDS:", len(dictionary_fields))

print("\nCOLUMNS WITHOUT DESCRIPTIONS:")
for field in sorted(data_columns - dictionary_fields):
    print("-", field)

print("\nDICTIONARY FIELDS NOT IN DATASET:")
for field in sorted(dictionary_fields - data_columns):
    print("-", field)
