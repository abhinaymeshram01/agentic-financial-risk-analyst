import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from workflows.graph import build_graph
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from database.connection import engine
from tools.sql_tools import get_portfolio_summary,get_default_rate_by_loan_type,get_risk_exposure_by_dpd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)

def check_database_connection():
    """Verify that PostgreSQL is reachable."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

app = FastAPI(
    title="Agentic Financial Risk Analyst API",
    description=(
        "An AI-powered financial risk analysis system "
        "using multi-agent orchestration."
    ),
    version="1.1.0"
)

workflow = build_graph()

class AnalysisRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=5,
        max_length=2000,
        description="Financial risk analysis query"
    )

class AnalysisResponse(BaseModel):
    query: str
    selected_agents: list[str]
    report: str

@app.get("/")
def root():
    return {
        "message": "Agentic Financial Risk Analyst API",
        "status": "running"
    }

@app.get("/health")
@app.get("/health/live")
def liveness_check():
    """Confirm that the API process is running."""
    return {
        "status": "alive",
        "service": "financial-risk-analyst"
    }

@app.get("/health/ready")
def readiness_check():
    """Confirm that the API and its database dependency are available."""
    try:
        check_database_connection()

        return {
            "status": "ready",
            "service": "financial-risk-analyst",
            "dependencies": {
                "database": "connected"
            }
        }

    except SQLAlchemyError:
        logger.exception("Database readiness check failed")

        raise HTTPException(
            status_code=503,
            detail="Service is not ready: database unavailable."
        )

@app.get("/portfolio/summary")
def portfolio_summary():
    """Return overall loan portfolio metrics."""
    try:
        return get_portfolio_summary()

    except SQLAlchemyError:
        logger.exception("Failed to retrieve portfolio summary")
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve portfolio summary."
        )


@app.get("/portfolio/loan-types")
def portfolio_loan_types():
    """Return portfolio metrics grouped by loan type."""
    try:
        return get_default_rate_by_loan_type()

    except SQLAlchemyError:
        logger.exception("Failed to retrieve loan type metrics")
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve loan type metrics."
        )


@app.get("/portfolio/dpd")
def portfolio_dpd():
    """Return risk exposure grouped by days past due."""
    try:
        return get_risk_exposure_by_dpd()

    except SQLAlchemyError:
        logger.exception("Failed to retrieve DPD risk metrics")
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve DPD risk metrics."
        )

@app.post("/analyze", response_model=AnalysisResponse)
def analyze(request: AnalysisRequest):

    logger.info("Received financial risk analysis request")

    initial_state = {
        "user_query": request.query,
        "task_type": None,
        "current_agent": None,
        "sql_results": None,
        "risk_results": None,
        "web_results": None,
        "final_response": None,
        "errors": []
    }

    try:
        result = workflow.invoke(initial_state)

        report = result.get("final_response")

        if not report:
            logger.error("Workflow completed without generating a report")

            raise HTTPException(
                status_code=500,
                detail="Analysis completed but no report was generated."
            )

        logger.info(
            "Analysis completed. Selected agents: %s",
            result.get("task_type")
        )

        return AnalysisResponse(
            query=request.query,
            selected_agents=result.get("task_type") or [],
            report=report
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Financial risk analysis failed")

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing the analysis."
        )