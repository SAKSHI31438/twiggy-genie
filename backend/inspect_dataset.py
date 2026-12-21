
import json
import csv
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data" / "raw"


def inspect_json(filename):
    path = DATA_DIR / filename

    print(f"\n{'=' * 60}")
    print(f"JSON FILE: {filename}")
    print("=" * 60)

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("Top-level type:", type(data).__name__)

    if isinstance(data, list):
        print("Total records:", len(data))

        if data:
            print("\nFirst record:")
            print(json.dumps(data[0], indent=2, ensure_ascii=False))

            print("\nFields:")
            print(list(data[0].keys()))

    elif isinstance(data, dict):
        print("Top-level keys:", list(data.keys()))

        for key, value in data.items():
            if isinstance(value, list):
                print(f"{key}: {len(value)} records")

                if value:
                    print("First record:")
                    print(json.dumps(value[0], indent=2, ensure_ascii=False))
                    print("Fields:", list(value[0].keys()))

            else:
                print(f"{key}: {type(value).__name__}")


def inspect_csv(filename):
    path = DATA_DIR / filename

    print(f"\n{'=' * 60}")
    print(f"CSV FILE: {filename}")
    print("=" * 60)

    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        print("Columns:", reader.fieldnames)

        rows = list(reader)
        print("Total records:", len(rows))

        if rows:
            print("\nFirst record:")
            print(json.dumps(rows[0], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    inspect_json("restaurants.json")
    inspect_json("dishes.json")
    inspect_json("intents.json")

    inspect_csv("restaurants.csv")
    inspect_csv("dishes.csv")
