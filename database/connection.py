from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from config.settings import settings

if not settings.DATABASE_URL:
    raise ValueError(
        "DataBase_URL is missing. check your .env file"
    )

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

def test_database_connection():
    """Check whether PostgreSQL is acessible"""

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("select version();")
            )
            print("PostgreSQL connection sucessful:")
            print(result.scalar())
    except SQLAlchemyError as error:
        print("Database connection failed")
        print(error)

if __name__ == "__main__":
    test_database_connection()