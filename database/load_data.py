import pandas as pd
from sqlalchemy import text
from database.connection import engine


def load_data():
    customers = pd.read_csv("data/raw/customers.csv")
    loans = pd.read_csv("data/raw/loans.csv", parse_dates=["origination_date", "maturity_date"])

    with engine.connect() as connection:
        customer_count = connection.execute(
            text("SELECT COUNT(*) FROM customers")
        ).scalar()

        loan_count = connection.execute(
            text("SELECT COUNT(*) FROM loans")
        ).scalar()

    # Insert customers only if the table is empty.
    if customer_count == 0:
        print("Loading customer records...")

        customers.to_sql(
            name="customers",
            con=engine,
            if_exists="append",
            index=False,
            chunksize=1000
        )
    else:
        print(f"Customers already exist: {customer_count}. Skipping.")

    # Insert loans only if the table is empty.
    if loan_count == 0:
        print("Loading loan records...")

        loans.to_sql(
            name="loans",
            con=engine,
            if_exists="append",
            index=False,
            chunksize=1000
        )
    else:
        print(f"Loans already exist: {loan_count}. Skipping.")

    print("\nData loading completed!")

    with engine.connect() as connection:
        print(
            "Customers:",
            connection.execute(
                text("SELECT COUNT(*) FROM customers")
            ).scalar()
        )

        print(
            "Loans:",
            connection.execute(
                text("SELECT COUNT(*) FROM loans")
            ).scalar()
        )


if __name__ == "__main__":
    load_data()
