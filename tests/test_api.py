import pytest
from fastapi.testclient import TestClient
from api.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"

def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_analyze_rejects_short_query(client):
    response = client.post(
        "/analyze",
        json={"query": "Hi"}
    )

    assert response.status_code == 422

def test_analyze_rejects_missing_query(client):
    response = client.post(
        "/analyze",
        json={}
    )

    assert response.status_code == 422

def test_analyze_success(client, monkeypatch):
    mock_result = {
        "task_type": ["sql_analytics", "risk_analysis"],
        "final_response": "Portfolio risk analysis completed."
    }

    def mock_invoke(state):
        assert state["user_query"] == "Analyze the loan portfolio risk"
        return mock_result

    monkeypatch.setattr(
        "api.main.workflow.invoke",
        mock_invoke
    )

    response = client.post(
        "/analyze",
        json={"query": "Analyze the loan portfolio risk"}
    )

    assert response.status_code == 200
    assert response.json()["selected_agents"] == [
        "sql_analytics",
        "risk_analysis"
    ]
    assert response.json()["report"] == (
        "Portfolio risk analysis completed."
    )

def test_analyze_handles_workflow_exception(client, monkeypatch):
    def mock_invoke(state):
        raise RuntimeError("Database connection failed")

    monkeypatch.setattr(
        "api.main.workflow.invoke",
        mock_invoke
    )

    response = client.post(
        "/analyze",
        json={"query": "Analyze the loan portfolio risk"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An internal error occurred while processing the analysis."
    )

def test_analyze_handles_missing_report(client, monkeypatch):
    mock_result = {
        "task_type": ["sql_analytics"],
        "final_response": None
    }

    def mock_invoke(state):
        return mock_result

    monkeypatch.setattr(
        "api.main.workflow.invoke",
        mock_invoke
    )

    response = client.post(
        "/analyze",
        json={"query": "Analyze the loan portfolio risk"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Analysis completed but no report was generated."
    )