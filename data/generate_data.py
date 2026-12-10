from pathlib import Path
import numpy as np
import pandas as pd


RANDOM_SEED = 42
NUMBER_OF_CUSTOMERS = 5000
NUMBER_OF_LOANS = 8000

rng = np.random.default_rng(RANDOM_SEED)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_customers():
    customer_ids = np.arange(1, NUMBER_OF_CUSTOMERS + 1)

    customer_types = rng.choice(
        ["Individual", "Business"],
        size=NUMBER_OF_CUSTOMERS,
        p=[0.80, 0.20]
    )

    industries = rng.choice(
        ["Technology", "Healthcare", "Manufacturing",
         "Retail", "Finance", "Real Estate"],
        size=NUMBER_OF_CUSTOMERS
    )

    regions = rng.choice(
        ["North", "South", "East", "West", "Central"],
        size=NUMBER_OF_CUSTOMERS
    )

    annual_income = np.where(
        customer_types == "Individual",
        rng.lognormal(mean=11.0, sigma=0.5, size=NUMBER_OF_CUSTOMERS),
        rng.lognormal(mean=15.0, sigma=0.6, size=NUMBER_OF_CUSTOMERS)
    )

    credit_scores = np.clip(
        rng.normal(680, 70, NUMBER_OF_CUSTOMERS),
        300,
        850
    ).astype(int)

    return pd.DataFrame({
        "customer_id": customer_ids,
        "customer_type": customer_types,
        "industry": industries,
        "region": regions,
        "annual_income": annual_income.round(2),
        "credit_score": credit_scores
    })


def generate_loans(customers):
    loan_ids = np.arange(1, NUMBER_OF_LOANS + 1)

    customer_ids = rng.choice(
        customers["customer_id"],
        size=NUMBER_OF_LOANS
    )

    loan_types = rng.choice(
        ["Personal", "Mortgage", "Business", "Auto"],
        size=NUMBER_OF_LOANS,
        p=[0.30, 0.30, 0.20, 0.20]
    )

    principal_amount = rng.uniform(
        50000, 5000000, NUMBER_OF_LOANS
    ).round(2)

    outstanding_balance = (
        principal_amount * rng.uniform(
            0.10, 1.00, NUMBER_OF_LOANS
        )
    ).round(2)

    interest_rate = rng.uniform(
        5.0, 18.0, NUMBER_OF_LOANS
    ).round(2)

    days_past_due = rng.choice(
        [0, 15, 30, 60, 90, 120],
        size=NUMBER_OF_LOANS,
        p=[0.70, 0.10, 0.08, 0.05, 0.04, 0.03]
    )

    collateral_value = (
        principal_amount * rng.uniform(
            0.0, 1.5, NUMBER_OF_LOANS
        )
    ).round(2)

    probability_of_default = np.clip(
        0.02
        + (days_past_due / 120) * 0.25
        + rng.uniform(0, 0.08, NUMBER_OF_LOANS),
        0.01,
        0.80
    ).round(4)

    loss_given_default = np.clip(
        1 - collateral_value / np.maximum(
            principal_amount, 1
        ) + rng.uniform(0.05, 0.30, NUMBER_OF_LOANS),
        0.05,
        0.95
    ).round(4)

    default_flag = rng.binomial(
        1,
        probability_of_default
    )

    origination_dates = pd.to_datetime(
        rng.choice(
            pd.date_range("2020-01-01", "2025-01-01"),
            size=NUMBER_OF_LOANS
        )
    )

    maturity_dates = (
        origination_dates
        + pd.to_timedelta(
            rng.integers(365, 365 * 10, NUMBER_OF_LOANS),
            unit="D"
        )
    )

    return pd.DataFrame({
        "loan_id": loan_ids,
        "customer_id": customer_ids,
        "loan_type": loan_types,
        "origination_date": origination_dates,
        "maturity_date": maturity_dates,
        "principal_amount": principal_amount,
        "outstanding_balance": outstanding_balance,
        "interest_rate": interest_rate,
        "days_past_due": days_past_due,
        "collateral_value": collateral_value,
        "probability_of_default": probability_of_default,
        "loss_given_default": loss_given_default,
        "default_flag": default_flag
    })


if __name__ == "__main__":
    customers_df = generate_customers()
    loans_df = generate_loans(customers_df)

    customers_df.to_csv(
        OUTPUT_DIR / "customers.csv",
        index=False
    )

    loans_df.to_csv(
        OUTPUT_DIR / "loans.csv",
        index=False
    )

    print("Synthetic portfolio data generated successfully!")
    print("Customers:", customers_df.shape)
    print("Loans:", loans_df.shape)
    print("Default rate:", round(loans_df["default_flag"].mean(), 4))
