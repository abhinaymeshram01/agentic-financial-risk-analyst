from sqlalchemy import text
from database.connection import engine

def create_tables():
    """Create Database tables using schema.sql."""

    with open("database/schema.sql", "r",encoding="utf-8") as file:
        schema = file.read()

    statements = [
        statement.strip()
        for statement in schema.split(";")
        if statement.strip()
    ]

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

if __name__ == "__main__":
    create_tables()