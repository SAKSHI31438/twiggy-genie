from app.database.connection import (
    test_database_connection as check_database_connection
)


def test_database_connection_works():
    assert check_database_connection() is True


if __name__ == "__main__":
    assert check_database_connection() is True
    print("Database connection successful!")