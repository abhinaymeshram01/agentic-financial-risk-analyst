from config.llm import get_llm

def classify_query(user_query: str) -> list[str]:
    """Select one or more specialist agents for the user's query."""

    if not user_query.strip():
        raise ValueError("User query cannot be empty.")

    llm = get_llm()

    prompt = f"""
You are the supervisor of an Agentic Financial Risk Analyst.

Select ALL specialist agents required to answer the user's query.

Available specialists:
- sql_analytics: Portfolio metrics, loan counts, outstanding
  balance, default rates, or database queries.
- risk_analysis: Expected loss, PD, LGD, EAD, stress testing,
  scenario analysis, or financial risk calculations.
- web_research: Current financial information, external research,
  or recent regulatory developments.

Rules:
1. Select every specialist relevant to the user's request.
2. Select multiple specialists when the query requires them.
3. Do not select irrelevant specialists.
4. Do not select report_generation. It runs automatically afterward.
5. Return ONLY category names separated by commas.
6. Do not include explanations or Markdown.

Examples:

Query: What is our total outstanding loan balance?
Answer: sql_analytics

Query: Calculate expected credit loss and stress scenarios.
Answer: risk_analysis

Query: Analyze our loan portfolio and compare the findings
with current RBI credit risk guidelines.
Answer: sql_analytics,risk_analysis,web_research

Query: Find the latest RBI updates on banking regulations.
Answer: web_research

User query:
{user_query}
"""

    response = llm.invoke(prompt)
    content = response.content

    if isinstance(content, str):
        category_text = content
    elif isinstance(content, list):
        category_text = "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
            and block.get("text")
        )
    else:
        category_text = str(content)

    selected_categories = [
        category.strip().lower()
        for category in category_text.replace("\n", ",").split(",")
        if category.strip()
    ]

    valid_categories = {
        "sql_analytics",
        "risk_analysis",
        "web_research"
    }

    invalid_categories = set(selected_categories) - valid_categories

    if invalid_categories:
        raise ValueError(
            f"Invalid categories returned by supervisor: "
            f"{invalid_categories}"
        )

    if not selected_categories:
        raise ValueError(
            "Supervisor did not select any specialist."
        )

    # Remove duplicates while preserving order.
    return list(dict.fromkeys(selected_categories))