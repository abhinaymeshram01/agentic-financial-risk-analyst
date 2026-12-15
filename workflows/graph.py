from langgraph.graph import StateGraph, START, END
from workflows.state import FinancialRiskState
from workflows.supervisor import classify_query
from agents.sql_analytics_agent import run_sql_analytics
from agents.risk_analysis_agent import run_risk_analysis

def supervisor_node(state: FinancialRiskState):
    """Classify the user request. """

    task_type = classify_query(state["user_query"])

    print(f"\nsupervisor selected: {task_type}")

    return {
        "task_type": task_type
    }

def sql_analytics_node(state: FinancialRiskState):
    """Execute SQL analytics."""

    results = run_sql_analytics(state["user_query"])

    return {
        "sql_results": results["results"],
        "final_response": "SQL analytics completed successfully."
    }

def risk_analysis_node(state: FinancialRiskState):
    """Execute financial risk analysis."""

    results = run_risk_analysis(state["user_query"])

    print("\nRisk agent returned:", results)

    return {
        "risk_results": results["results"],
        "final_response": "Risk analysis completed successfully."
    }

def route_query(state: FinancialRiskState) -> str:
    """Route the request based on supervisor classification."""

    task_type = state["task_type"]

    valid_routes = {
        "sql_analytics",
        "risk_analysis",
        "document_research",
        "web_research",
        "report_generation"
    }

    if task_type not in valid_routes:
        raise ValueError(f"Invalid task type: {task_type}")

    return task_type

def build_graph():
    """Build and compile the financial risk workflow."""

    workflow = StateGraph(FinancialRiskState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("sql_analytics",sql_analytics_node)
    workflow.add_node("risk_analysis",risk_analysis_node)
    workflow.add_node(
        "document_research",
        lambda state: {"final_response": "Document Research Agent Selected"}
    )
    workflow.add_node(
        "web_research",
        lambda state: {"final_response": "Web Research Agent Selected"}
    )
    workflow.add_node(
        "report_generation",
        lambda state: {"final_response": "Report Generation Agent Selected"}
    )

    workflow.add_edge(START, "supervisor")
    workflow.add_conditional_edges(
        "supervisor",
        route_query,
        {
            "sql_analytics": "sql_analytics",
            "risk_analysis": "risk_analysis",
            "document_research": "document_research",
            "web_research": "web_research",
            "report_generation": "report_generation"
        }
    )
    workflow.add_edge('sql_analytics', END)
    workflow.add_edge('risk_analysis', END)
    workflow.add_edge('document_research', END)
    workflow.add_edge('web_research', END)
    workflow.add_edge('report_generation', END)

    return workflow.compile()

if __name__ == "__main__":
    app = build_graph()

    result = app.invoke({
        "user_query": "Show me the total portfolio outstanding amount.",
        "task_type": None,
        "sql_results": None,
        "risk_results": None,
        "document_results": None,
        "web_results": None,
        "final_response": None,
        "errors": []
    })

    print("\n========== WORKFLOW RESULT ==========")
    print("User Query:", result.get("user_query"))
    print("Selected Task:", result.get("task_type"))
    print("Agent Response:", result.get("final_response"))
    print("Risk Results:", result.get("risk_results"))
    print("SQL Results:", result.get("sql_results"))