from sqlalchemy import text
from database.connection import engine
from tools.sql_tools import get_portfolio_summary

def calculate_expected_loss(pd, lgd, ead):
    """
    Calculate Expected Credit Loss.

    PD: Probability of Default (0 to 1)
    LGD: Loss Given Default (0 to 1)
    EAD: Exposure at Default
    """

    if not 0 <= pd <= 1:
        raise ValueError("PD must be between 0 and 1.")

    if not 0 <= lgd <= 1:
        raise ValueError("LGD must be between 0 and 1.")

    if ead < 0:
        raise ValueError("EAD cannot be negative.")

    expected_loss = pd * lgd * ead

    return round(expected_loss, 2)

def calculate_portfolio_expected_loss():
    """
    Calculate total portfolio expected loss using:
    ECL = PD * LGD * EAD

    Outstanding balance is used as EAD.
    """

    query = text("""
        SELECT
            SUM(
                probability_of_default
                * loss_given_default
                * outstanding_balance
            ) AS total_expected_loss
        FROM loans
    """)

    with engine.connect() as connection:
        result = connection.execute(query).scalar()

    return round(float(result or 0), 2)

def calculate_stress_scenario(pd_multiplier):
    """
    Simulate portfolio expected loss under stressed PD.

    pd_multiplier: Multiplier applied to each loan's PD.
    """

    if pd_multiplier < 0:
        raise ValueError("PD multiplier cannot be negative.")

    query = text("""
        SELECT
            SUM(
                LEAST(probability_of_default * :multiplier, 1.0)
                * loss_given_default
                * outstanding_balance
            ) AS stressed_expected_loss
        FROM loans
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"multiplier": pd_multiplier}
        ).scalar()

    return round(float(result or 0), 2)

def get_expected_loss_by_loan_type():
    """
    Calculate expected credit loss grouped by loan type.
    """

    query = text("""
        SELECT
            loan_type,
            COUNT(*) AS total_loans,
            SUM(
                probability_of_default
                * loss_given_default
                * outstanding_balance
            ) AS expected_loss,
            ROUND(
                AVG(probability_of_default) * 100, 2
            ) AS average_pd
        FROM loans
        GROUP BY loan_type
        ORDER BY expected_loss DESC
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [
        {
            "loan_type": row["loan_type"],
            "total_loans": row["total_loans"],
            "expected_loss": round(float(row["expected_loss"] or 0), 2),
            "average_pd": float(row["average_pd"] or 0)
        }
        for row in results
    ]

def get_complete_risk_summary():
    """Combine portfolio analytics and risk calculations."""

    return {
        "portfolio_summary": get_portfolio_summary(),
        "portfolio_expected_loss": calculate_portfolio_expected_loss(),
        "expected_loss_by_loan_type": get_expected_loss_by_loan_type(),
        "stress_scenarios": {
            "baseline": calculate_stress_scenario(1.0),
            "moderate": calculate_stress_scenario(1.5),
            "severe": calculate_stress_scenario(2.0)
        }
    }