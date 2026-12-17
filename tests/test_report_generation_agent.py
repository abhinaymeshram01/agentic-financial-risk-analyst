from types import SimpleNamespace
import agents.report_generation_agent as report_agent

def test_build_report_context():
    state = {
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
    assert "DOCUMENT RESEARCH" not in context

def test_build_report_context_handles_missing_results():
    context = report_agent.build_report_context({})

    assert "No results available from this agent." in context

def test_generate_risk_report(monkeypatch):
    expected_report = "Portfolio risk report based on synthetic data."

    class FakeLLM:
        def invoke(self, prompt):
            assert "SYNTHETIC data" in prompt
            assert "Portfolio Analytics" in prompt
            assert "Document and Regulatory Findings" not in prompt

            return SimpleNamespace(content=expected_report)

    monkeypatch.setattr(
        report_agent,
        "get_llm",
        lambda: FakeLLM()
    )

    state = {
        "user_query": "Generate a portfolio risk report.",
        "sql_results": {"total_loans": 8000},
        "risk_results": {"expected_loss": 454695574.82},
        "web_results": {"sources": ["RBI"]},
    }

    result = report_agent.generate_risk_report(state)

    assert result["agent"] == "report_generation"
    assert result["query"] == state["user_query"]
    assert result["report"] == expected_report

def test_generate_risk_report_handles_list_response(monkeypatch):
    class FakeLLM:
        def invoke(self, prompt):
            return SimpleNamespace(
                content=[
                    {"type": "text", "text": "Executive Summary"},
                    {"type": "image", "image": "ignored"},
                    {"type": "text", "text": "Risk Assessment"},
                ]
            )

    monkeypatch.setattr(
        report_agent,
        "get_llm",
        lambda: FakeLLM()
    )

    result = report_agent.generate_risk_report(
        {"user_query": "Generate a risk report."}
    )

    assert result["report"] == "Executive Summary\nRisk Assessment"

def test_run_report_generation(monkeypatch):
    expected_report = "Generated report."

    monkeypatch.setattr(
        report_agent,
        "generate_risk_report",
        lambda state: {
            "agent": "report_generation",
            "query": state["user_query"],
            "report": expected_report,
        }
    )

    result = report_agent.run_report_generation(
        {"user_query": "Generate a report."}
    )

    assert result["report"] == expected_report