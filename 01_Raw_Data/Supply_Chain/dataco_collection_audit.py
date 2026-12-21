
import os
import glob
import pandas as pd

folder = os.path.dirname(os.path.abspath(__file__))

print("=" * 65)
print("NEXUS 360 - DATACO COLLECTION AUDIT")
print("=" * 65)

files = glob.glob(os.path.join(folder, "*.csv"))

if not files:
    print("ERROR: No CSV files found!")
    raise SystemExit

for file_path in files:

    print("\n" + "=" * 65)
    print("FILE:", os.path.basename(file_path))
    print("=" * 65)

    print("File Size (MB):",
          round(os.path.getsize(file_path) / (1024 * 1024), 2))

    try:
        df = pd.read_csv(file_path, encoding="latin1")

        print("File Status: Available")
        print("Total Records:", len(df))
        print("Total Columns:", len(df.columns))

        print("\nCOLUMN NAMES:")
        print(list(df.columns))

        print("\nFIRST 5 RECORDS:")
        print(df.head().to_string(index=False))

    except Exception as error:
        print("AUDIT ERROR:", error)

print("\n" + "=" * 65)
print("DATACO INITIAL COLLECTION AUDIT COMPLETED")
print("=" * 65)
