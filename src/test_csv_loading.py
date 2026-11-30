
import csv
from pathlib import Path

file_path = Path(__file__).resolve().parent.parent / "data" / "stock.csv"

with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    print("DETECTED HEADERS:")
    print(repr(reader.fieldnames))

    print("\nFIRST ROW:")
    print(next(reader, None))

    print("\nFILE LOCATION:")
    print(file_path)
