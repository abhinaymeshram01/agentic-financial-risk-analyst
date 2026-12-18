from sqlalchemy import text
from database.connection import engine
from decimal import Decimal

def serialize_record(row):
    """Convert a SQL result row into JSON-friendly values."""
    return {
        key: float(value) if isinstance(value, Decimal) else value
        for key, value in row.items()
    }

def serialize_rows(rows):
    """Convert multiple SQL result rows into JSON-friendly dictionaries."""
    return [serialize_record(row) for row in rows]

def get_portfolio_summary():
    query = text("""
        SELECT
            COUNT(*) AS total_loans,
            SUM(outstanding_balance) AS total_outstanding,
            SUM(principal_amount) AS total_principal,
            SUM(CASE WHEN default_flag = 1 THEN 1 ELSE 0 END)
                AS defaulted_loans,
            ROUND(
                AVG(default_flag::NUMERIC) * 100, 2
            ) AS default_rate
        FROM loans
    """)

    with engine.connect() as connection:
        result = connection.execute(query).mappings().one()

    return serialize_record(result)

def get_default_rate_by_loan_type():
    query = text("""
        SELECT
            loan_type,
            COUNT(*) AS total_loans,
            SUM(outstanding_balance) AS total_outstanding,
            SUM(principal_amount) AS total_principal,
            SUM(default_flag) AS defaulted_loans,
            ROUND(
                AVG(default_flag::NUMERIC) * 100, 2
            ) AS default_rate
        FROM loans
        GROUP BY loan_type
        ORDER BY default_rate DESC
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return serialize_rows(results)

def get_risk_exposure_by_dpd():
    query = text("""
        SELECT
            days_past_due,
            COUNT(*) AS total_loans,
            SUM(outstanding_balance) AS total_exposure,
            ROUND(
                AVG(probability_of_default) * 100, 2
            ) AS average_pd
        FROM loans
        GROUP BY days_past_due
        ORDER BY days_past_due
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return serialize_rows(results)
