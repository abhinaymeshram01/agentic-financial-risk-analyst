from tools.risk_tools import calculate_portfolio_expected_loss,calculate_stress_scenario,get_expected_loss_by_loan_type,get_complete_risk_summary

def run_risk_analysis(user_query: str) -> dict:
    """Execute financial risk analysis using deterministic tools."""

    query = user_query.lower()

    if "stress" in query or "scenario" in query:
        results = {
            "baseline": calculate_stress_scenario(1.0),
            "moderate": calculate_stress_scenario(1.5),
            "severe": calculate_stress_scenario(2.0)
        }

    elif "loan type" in query:
        results = get_expected_loss_by_loan_type()

    elif "summary" in query or "complete" in query:
        results = get_complete_risk_summary()

    else:
        results = {
            "portfolio_expected_loss": calculate_portfolio_expected_loss()
        }

    return {
        "agent": "risk_analysis",
        "query": user_query,
        "results": results
    }