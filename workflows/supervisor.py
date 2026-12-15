from config.llm import get_llm

def classify_query(user_query: str) -> str:
    """classify the users query into specialist task."""

    llm = get_llm()

    prompt = f"""
    You are the supervisor of an gentic Financial Risk Analyst.

    Classify the user's query into exactly ONE Category:
    - sql_analytics: Portfolio metrics, loan counts, outstanding balance, default rates, or database queries.
    - risk_analysis: Expected loss, PD, LGD, EAD, stress, testing, or financial risk calculations.
    - document_research: Questions about uploaded financial documents, policies, or regulations.
    - web_research: Current financial information or external research.
    - report_generation: Requests to combine finding into a structured analytical report.

    user_query:
    {user_query}

    Return only the category name.
    """

    Response = llm.invoke(prompt)

    category = Response.content[0]['text']

    valid_categories = {
        "sql_analytics",
        "risk_analysis",
        "document_research",
        "web_research",
        "report_generation"
    }

    if category not in valid_categories:
        raise ValueError(
            f"Invalid task category returned by supervisor: {category}"
        )
    
    return category