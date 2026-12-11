from sqlalchemy import text
from database.connection import engine


def check_counts():
    with engine.connect() as connection:
        customers = connection.execute(
            text("SELECT COUNT(*) FROM customers")
        ).scalar()

        loans = connection.execute(
            text("SELECT COUNT(*) FROM loans")
        ).scalar()

        print("========== DATABASE RECORD COUNTS ==========")
        print(f"Customers: {customers}")
        print(f"Loans: {loans}")


if __name__ == "__main__":
    check_counts()
