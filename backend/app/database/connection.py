
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME", "twiggy_genie")

if not MONGODB_URI:
    raise ValueError("MONGODB_URI is missing from backend/.env")

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000,
    tz_aware=True
)

db = client[DATABASE_NAME]


def test_database_connection():
    try:
        client.admin.command("ping")
        print("MongoDB connection successful!")
        print(f"Connected database: {DATABASE_NAME}")
        return True

    except Exception as error:
        print("MongoDB connection failed!")
        print(f"Error: {error}")
        return False
