from agents.report_generation_agent import build_report_context,generate_risk_report
from unittest.mock import patch

def test_build_report_context():
    state = {
        "user_query": "Analyze portfolio risk",
        "sql_results": {"total_loans": 8000},
        "risk_results": {"expected_loss": 100000},
        "document_results": None,
        "web_results": {"summary": "Sample research"}
    }

    context = build_report_context(state)

    assert "SQL ANALYTICS" in context
    assert "RISK ANALYSIS" in context
    assert "DOCUMENT RESEARCH" in context
    assert "WEB RESEARCH" in context
    assert "No results available" in context

def test_generate_risk_report():
    state = {
        "user_query": "Analyze portfolio risk",
        "sql_results": {"total_loans": 8000},
        "risk_results": {"expected_loss": 100000},
        "document_results": None,
        "web_results": None
    }

    mock_response = type(
        "Response",
        (),
        {"content": "1. Executive Summary\nPortfolio risk report."}
    )()

    with patch(
        "agents.report_generation_agent.get_llm"
    ) as mock_llm:

        mock_llm.return_value.invoke.return_value = mock_response

        result = generate_risk_report(state)

    assert result["agent"] == "report_generation"
    assert result["query"] == "Analyze portfolio risk"
    assert "Executive Summary" in result["report"]


def test_generate_risk_report_includes_regulatory_guardrails():
    state = {
        "user_query": "Analyze portfolio risk against RBI guidelines",
        "sql_results": {"total_loans": 8000},
        "risk_results": {"portfolio_expected_loss": 100000},
        "document_results": None,
        "web_results": {
            "summary": "Preliminary research",
            "sources": [
                {
                    "title": "RBI notification",
                    "document_status": "UNVERIFIED",
                    "publication_date": None
                }
            ]
        }
    }

    mock_response = type(
        "Response",
        (),
        {"content": "Preliminary report."}
    )()

    with patch(
        "agents.report_generation_agent.get_llm"
    ) as mock_llm:

        mock_llm.return_value.invoke.return_value = mock_response

        generate_risk_report(state)

        prompt = mock_llm.return_value.invoke.call_args[0][0]

    normalized_prompt = " ".join(prompt.split())

    assert (
        "Never make regulatory compliance conclusions using UNVERIFIED sources."
        in normalized_prompt
    )

    assert (
        "Never describe illustrative ECL calculations as regulatory provisioning requirements."
        in normalized_prompt
    )

    assert (
        "Do not identify compliance gaps unless verified regulatory requirements"
        in normalized_prompt
    )