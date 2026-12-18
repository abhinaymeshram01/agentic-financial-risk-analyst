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
    assert response.json()["status"] == "alive"

def test_liveness_endpoint(client):
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"

def test_readiness_endpoint_success(client, monkeypatch):
    def mock_database_check():
        return None

    monkeypatch.setattr(
        "api.main.check_database_connection",
        mock_database_check
    )

    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["dependencies"]["database"] == "connected"

def test_readiness_endpoint_database_failure(client, monkeypatch):
    from sqlalchemy.exc import OperationalError

    def mock_database_check():
        raise OperationalError(
            "SELECT 1",
            {},
            Exception("Connection failed")
        )

    monkeypatch.setattr(
        "api.main.check_database_connection",
        mock_database_check
    )

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Service is not ready: database unavailable."
    )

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

def test_portfolio_summary_endpoint(client, monkeypatch):
    mock_data = {
        "total_loans": 8000,
        "total_outstanding": 11204058558.51,
        "total_principal": 20332523187.31,
        "defaulted_loans": 771,
        "default_rate": 9.64
    }

    monkeypatch.setattr(
        "api.main.get_portfolio_summary",
        lambda: mock_data
    )

    response = client.get("/portfolio/summary")

    assert response.status_code == 200
    assert response.json() == mock_data


def test_portfolio_loan_types_endpoint(client, monkeypatch):
    mock_data = [
        {
            "loan_type": "Business",
            "total_loans": 1635,
            "total_outstanding": 2325092200.44,
            "total_principal": 4136251845.86,
            "defaulted_loans": 166,
            "default_rate": 10.15
        }
    ]

    monkeypatch.setattr(
        "api.main.get_default_rate_by_loan_type",
        lambda: mock_data
    )

    response = client.get("/portfolio/loan-types")

    assert response.status_code == 200
    assert response.json() == mock_data

def test_portfolio_dpd_endpoint(client, monkeypatch):
    mock_data = [
        {
            "days_past_due": 30,
            "total_loans": 500,
            "total_exposure": 1000000.0,
            "average_pd": 12.5
        }
    ]

    monkeypatch.setattr(
        "api.main.get_risk_exposure_by_dpd",
        lambda: mock_data
    )

    response = client.get("/portfolio/dpd")

    assert response.status_code == 200
    assert response.json() == mock_data


@pytest.mark.parametrize(
    ("endpoint", "function_name"),
    [
        ("/portfolio/summary", "get_portfolio_summary"),
        ("/portfolio/loan-types", "get_default_rate_by_loan_type"),
        ("/portfolio/dpd", "get_risk_exposure_by_dpd"),
    ]
)
def test_portfolio_endpoint_database_failure(
    client,
    monkeypatch,
    endpoint,
    function_name
):
    from sqlalchemy.exc import OperationalError

    def mock_database_failure():
        raise OperationalError(
            "SELECT",
            {},
            Exception("Connection failed")
        )

    monkeypatch.setattr(
        f"api.main.{function_name}",
        mock_database_failure
    )

    response = client.get(endpoint)

    assert response.status_code == 503