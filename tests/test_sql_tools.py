from tools.sql_tools import get_portfolio_summary, get_default_rate_by_loan_type, get_risk_exposure_by_dpd
import json

def test_portfolio_summary():
    print("\n========== PORTFOLIO SUMMARY ==========")

    result = get_portfolio_summary()

    for key, value in result.items():
        print(f"{key}: {value}")


def test_default_rate_by_loan_type():
    print("\n========== DEFAULT RATE BY LOAN TYPE ==========")

    results = get_default_rate_by_loan_type()

    for row in results:
        print(row)


def test_risk_exposure_by_dpd():
    print("\n========== RISK EXPOSURE BY DPD ==========")

    results = get_risk_exposure_by_dpd()

    for row in results:
        print(row)


if __name__ == "__main__":
    test_portfolio_summary()
    test_default_rate_by_loan_type()
    test_risk_exposure_by_dpd()

    print("\n========== JSON SERIALIZATION TEST ==========")

    summary = get_portfolio_summary()
    loan_types = get_default_rate_by_loan_type()
    dpd_risk = get_risk_exposure_by_dpd()

    print(json.dumps({
        "portfolio_summary": summary,
        "loan_type_analysis": loan_types,
        "dpd_risk_analysis": dpd_risk
    }, indent=4))
