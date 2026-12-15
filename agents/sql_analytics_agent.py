from tools.sql_tools import get_portfolio_summary, get_default_rate_by_loan_type, get_risk_exposure_by_dpd

def run_sql_analytics(user_query: str) -> dict:
    """Execute portfolio analytics using existing SQL tools."""

    query = user_query.lower()

    if any(word in query for word in ["default", "loan type", "category"]):
        results = get_default_rate_by_loan_type()
    elif any(word in query for word in ["past due", "dpd", "exposure by"]):
        results = get_risk_exposure_by_dpd()
    else:
        results = get_portfolio_summary()

    return {
        "agent": "sql_analytics",
        "query": user_query,
        "results": results
    }