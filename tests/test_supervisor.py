import pytest
from types import SimpleNamespace
import workflows.supervisor as supervisor

class FakeLLM:
    """Mock LLM that returns a predefined response."""

    def __init__(self, response):
        self.response = response

    def invoke(self, prompt):
        return SimpleNamespace(content=self.response)

def mock_llm(monkeypatch, response):
    """Replace the real Gemini LLM with a predictable mock."""
    monkeypatch.setattr(
        supervisor,
        "get_llm",
        lambda: FakeLLM(response)
    )

@pytest.mark.parametrize(
    "query, response, expected",
    [
        (
            "Show me the total outstanding loan amount.",
            "sql_analytics",
            ["sql_analytics"],
        ),
        (
            "Calculate expected credit loss for the portfolio.",
            "risk_analysis",
            ["risk_analysis"],
        ),
        (
            "Research the latest RBI credit risk guidelines.",
            "web_research",
            ["web_research"],
        ),
        (
            "Analyze portfolio data and calculate expected loss.",
            "sql_analytics, risk_analysis",
            ["sql_analytics", "risk_analysis"],
        ),
    ],
)
def test_classify_query(monkeypatch, query, response, expected):
    mock_llm(monkeypatch, response)

    result = supervisor.classify_query(query)

    assert result == expected

def test_classify_query_removes_duplicate_categories(monkeypatch):
    mock_llm(
        monkeypatch,
        "sql_analytics, risk_analysis, sql_analytics"
    )

    result = supervisor.classify_query(
        "Analyze the portfolio and calculate risk."
    )

    assert result == ["sql_analytics", "risk_analysis"]

def test_classify_query_rejects_invalid_category(monkeypatch):
    mock_llm(monkeypatch, "unknown_agent")

    with pytest.raises(ValueError):
        supervisor.classify_query("Analyze the portfolio.")

def test_classify_query_rejects_malformed_category(monkeypatch):
    mock_llm(monkeypatch, "sql_,analytics")

    with pytest.raises(ValueError):
        supervisor.classify_query("Show outstanding loans.")

def test_classify_query_rejects_empty_query():
    with pytest.raises(ValueError):
        supervisor.classify_query("")

def test_classify_query_rejects_empty_response(monkeypatch):
    mock_llm(monkeypatch, "")

    with pytest.raises(ValueError):
        supervisor.classify_query("Analyze the portfolio.")