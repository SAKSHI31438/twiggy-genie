
import json
from pathlib import Path

from pymongo import ReplaceOne

from app.database.connection import db, client
from app.schemas.dataset import RestaurantSchema, DishSchema


# Project root / data / raw
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "raw"

RESTAURANTS_FILE = DATA_DIR / "restaurants.json"
DISHES_FILE = DATA_DIR / "dishes.json"


def load_json(file_path: Path):
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_restaurants(records):
    validated = []

    for record in records:
        restaurant = RestaurantSchema.model_validate(record)
        validated.append(restaurant.model_dump())

    return validated


def validate_dishes(records):
    validated = []

    for record in records:
        dish = DishSchema.model_validate(record)
        validated.append(dish.model_dump())

    return validated


def create_indexes():
    restaurants = db["restaurants"]
    dishes = db["dishes"]

    # Restaurant indexes
    restaurants.create_index("id", unique=True)
    restaurants.create_index("city")
    restaurants.create_index("cuisine")
    restaurants.create_index("is_open")
    restaurants.create_index([("city", 1), ("is_open", 1)])

    # Dish indexes
    dishes.create_index("id", unique=True)
    dishes.create_index("restaurant_id")
    dishes.create_index("veg_type")
    dishes.create_index("jain_friendly")
    dishes.create_index("allergens")
    dishes.create_index(
        [("restaurant_id", 1), ("veg_type", 1), ("price", 1)]
    )

    print("Database indexes created successfully.")


def import_records(collection_name, records):
    collection = db[collection_name]

    if not records:
        print(f"No records found for {collection_name}.")
        return

    operations = [
        ReplaceOne(
            {"id": record["id"]},
            record,
            upsert=True
        )
        for record in records
    ]

    result = collection.bulk_write(operations, ordered=False)

    print(f"\nCollection: {collection_name}")
    print(f"Records processed: {len(records)}")
    print(f"Inserted: {result.upserted_count}")
    print(f"Modified: {result.modified_count}")
    print(f"Matched without changes: {result.matched_count}")


def main():
    try:
        print("Starting Twiggy Genie dataset import...")

        client.admin.command("ping")
        print("MongoDB connection verified.")

        # Load original JSON files
        restaurant_records = load_json(RESTAURANTS_FILE)
        dish_records = load_json(DISHES_FILE)

        print(f"\nRestaurants loaded from JSON: {len(restaurant_records)}")
        print(f"Dishes loaded from JSON: {len(dish_records)}")

        # Validate records
        restaurants = validate_restaurants(restaurant_records)
        dishes = validate_dishes(dish_records)

        print("\nPydantic validation successful.")

        # Check dish-to-restaurant relationships
        restaurant_ids = {item["id"] for item in restaurants}

        invalid_dishes = [
            dish["id"]
            for dish in dishes
            if dish["restaurant_id"] not in restaurant_ids
        ]

        if invalid_dishes:
            raise ValueError(
                f"Dishes reference unknown restaurants: {invalid_dishes[:10]}"
            )

        print("All dish-to-restaurant references are valid.")

        # Create indexes
        create_indexes()

        # Import records
        import_records("restaurants", restaurants)
        import_records("dishes", dishes)

        # Verify final counts
        restaurant_count = db["restaurants"].count_documents({})
        dish_count = db["dishes"].count_documents({})

        print("\n========== IMPORT VERIFICATION ==========")
        print(f"Restaurants in MongoDB: {restaurant_count}")
        print(f"Dishes in MongoDB: {dish_count}")

        if restaurant_count != 120 or dish_count != 3000:
            raise RuntimeError(
                "Record count mismatch. Check the import results."
            )

        print("\nSUCCESS: All dataset records imported and verified!")

    except Exception as error:
        print(f"\nDATASET IMPORT FAILED: {error}")
        raise

    finally:
        client.close()


if __name__ == "__main__":
    main()
