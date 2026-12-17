import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from workflows.graph import build_graph

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)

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
def health_check():
    return {
        "status": "healthy",
        "service": "financial-risk-analyst"
    }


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