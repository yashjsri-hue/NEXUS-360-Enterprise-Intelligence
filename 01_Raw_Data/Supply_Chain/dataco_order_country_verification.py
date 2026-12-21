import pandas as pd

path = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
    r"\01_Raw_Data\Supply_Chain\DataCoSupplyChainDataset.csv"
)

df = pd.read_csv(path, encoding="latin1", low_memory=False)

print("=" * 75)
print("DATACO - ORDER COUNTRY VERIFICATION")
print("=" * 75)

print("\n[1] MOST FREQUENT ACTUAL ORDER COUNTRY LABELS")
print(df["Order Country"].value_counts(dropna=False).head(25).to_string())

print("\n[2] COUNTRIES IN THE FOUR US REGIONS")
us_regions = [
    "East of USA",
    "South of  USA",
    "US Center",
    "West of USA"
]

us_data = df[df["Order Region"].isin(us_regions)]

print(
    us_data["Order Country"]
    .value_counts(dropna=False)
    .to_string()
)

print("\n[3] COUNTRY LABELS IN NON-US REGIONS")
non_us_data = df[~df["Order Region"].isin(us_regions)]

print(
    non_us_data["Order Country"]
    .value_counts(dropna=False)
    .head(20)
    .to_string()
)

print("\n" + "=" * 75)
