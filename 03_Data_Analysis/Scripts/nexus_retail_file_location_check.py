from pathlib import Path

PROJECT_ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

print("=" * 90)
print("NEXUS 360 - ONLINE RETAIL FILE LOCATION CHECK")
print("=" * 90)

print("\n[1] SEARCHING FOR ALL CSV FILES CONTAINING RETAIL OR ONLINE")

matches = []

for file_path in PROJECT_ROOT.rglob("*"):
    if file_path.is_file():
        name = file_path.name.lower()

        if "retail" in name or "online" in name:
            matches.append(file_path)

if matches:
    for file_path in matches:
        print("\nFile:", file_path.name)
        print("Location:", file_path)
else:
    print("No files containing 'retail' or 'online' were found.")

print("\n[2] CHECKING FINAL CLEANED DATA FOLDER")

cleaned_folder = (
    PROJECT_ROOT
    / "02_Cleaned_Data"
    / "Final_Cleaned_Data"
)

if cleaned_folder.exists():
    for file_path in cleaned_folder.iterdir():
        if file_path.is_file():
            print(file_path.name)
else:
    print("Final cleaned data folder not found.")

print("\n" + "=" * 90)
print("DIAGNOSTIC COMPLETED")
print("=" * 90)
