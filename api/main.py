from fastapi import FastAPI
from pydantic import BaseModel, Field
from workflows.graph import build_graph

app = FastAPI(
    title="Agentic Financial Risk Analyst API",
    description=(
        "An AI-powered financial risk analysis system "
        "using multi-agent orchestration."
    ),
    version="1.0.0"
)

# Compile the LangGraph workflow once when the API module loads.
workflow = build_graph()

class AnalysisRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=5,
        max_length=2000,
        description="Financial risk analysis query"
    )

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

@app.post("/analyze")
def analyze(request: AnalysisRequest):

    initial_state = {
        "user_query": request.query,
        "task_type": None,
        "current_agent": None,
        "sql_results": None,
        "risk_results": None,
        "document_results": None,
        "web_results": None,
        "final_response": None,
        "errors": []
    }

    result = workflow.invoke(initial_state)

    return {
        "query": request.query,
        "selected_agents": result.get("task_type"),
        "report": result.get("final_response")
    }