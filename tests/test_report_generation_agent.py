from unittest.mock import MagicMock
from agents import report_generation_agent as report_agent

def test_build_report_context():
    state = {
        "task_type": [
            "sql_analytics",
            "risk_analysis",
            "web_research"
        ],
        "sql_results": {"total_loans": 8000},
        "risk_results": {"expected_loss": 454695574.82},
        "web_results": {"sources": ["RBI"]},
    }

    context = report_agent.build_report_context(state)

    assert "SQL ANALYTICS" in context
    assert "RISK ANALYSIS" in context
    assert "WEB RESEARCH" in context
    assert "8000" in context
    assert "454695574.82" in context
    assert "RBI" in context

def test_build_report_context_handles_missing_results():
    context = report_agent.build_report_context({})

    assert "Execution status unavailable" in context

def test_build_report_context_identifies_unselected_agent():
    state = {
        "task_type": ["sql_analytics", "risk_analysis"],
        "sql_results": {"total_loans": 8000},
        "risk_results": {"expected_loss": 454695574.82},
        "web_results": None,
    }

    context = report_agent.build_report_context(state)

    assert "8000" in context
    assert "454695574.82" in context
    assert (
        "This agent was not selected by the supervisor "
        "and was not executed."
    ) in context

def test_build_report_context_identifies_empty_results():
    state = {
        "task_type": ["sql_analytics"],
        "sql_results": None,
        "risk_results": None,
        "web_results": None,
    }

    context = report_agent.build_report_context(state)

    assert (
        "This agent was selected and executed, "
        "but returned no results."
    ) in context

def test_generate_risk_report(monkeypatch):
    mock_llm = MagicMock()
    mock_llm.invoke.return_value.content = "Generated financial risk report."

    monkeypatch.setattr(report_agent, "get_llm", lambda: mock_llm)

    state = {
        "user_query": "Analyze credit risk",
        "task_type": ["sql_analytics"],
        "sql_results": {"total_loans": 8000},
        "risk_results": None,
        "web_results": None,
    }

    result = report_agent.generate_risk_report(state)

    assert result["agent"] == "report_generation"
    assert result["query"] == "Analyze credit risk"
    assert result["report"] == "Generated financial risk report."

def test_generate_risk_report_handles_list_response(monkeypatch):
    mock_llm = MagicMock()
    mock_llm.invoke.return_value.content = [
        {"type": "text", "text": "Part one."},
        {"type": "text", "text": "Part two."},
    ]

    monkeypatch.setattr(report_agent, "get_llm", lambda: mock_llm)

    result = report_agent.generate_risk_report({
        "user_query": "Analyze credit risk",
        "task_type": [],
    })

    assert result["report"] == "Part one.\nPart two."

def test_run_report_generation(monkeypatch):
    expected_result = {
        "agent": "report_generation",
        "query": "Analyze credit risk",
        "report": "Generated report.",
    }

    monkeypatch.setattr(
        report_agent,
        "generate_risk_report",
        lambda state: expected_result,
    )

    result = report_agent.run_report_generation({
        "user_query": "Analyze credit risk"
    })

    assert result == expected_result