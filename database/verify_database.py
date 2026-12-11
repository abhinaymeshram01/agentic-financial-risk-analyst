from sqlalchemy import text
from database.connection import engine

def verify_database():
    queries = {
        "Total customers": "SELECT COUNT(*) FROM customers",
        "Total loans": "SELECT COUNT(*) FROM loans",
        "Unique customers with loans": """
            SELECT COUNT(DISTINCT customer_id)
            FROM loans
        """,
        "Invalid customer references": """
            SELECT COUNT(*)
            FROM loans l
            LEFT JOIN customers c
                ON l.customer_id = c.customer_id
            WHERE c.customer_id IS NULL
        """,
        "Defaulted loans": """
            SELECT COUNT(*)
            FROM loans
            WHERE default_flag = 1
        """
    }

    with engine.connect() as connection:
        print("========== DATABASE VERIFICATION ==========")

        for label, query in queries.items():
            result = connection.execute(text(query)).scalar()
            print(f"{label}: {result}")


if __name__ == "__main__":
    verify_database()
