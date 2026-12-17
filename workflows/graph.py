from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from workflows.state import FinancialRiskState
from workflows.supervisor import classify_query
from agents.sql_analytics_agent import run_sql_analytics
from agents.risk_analysis_agent import run_risk_analysis
from agents.web_research_agent import run_web_research
from agents.report_generation_agent import run_report_generation

def supervisor_node(state: FinancialRiskState):
    """Select the specialist agents required for the query."""

    selected_agents = classify_query(state["user_query"])

    print(f"\nSupervisor selected: {selected_agents}")

    return {
        "task_type": selected_agents
    }

def dispatch_workers(state: FinancialRiskState):
    """Dispatch selected specialists as parallel workers."""

    selected_agents = state["task_type"] or []

    valid_agents = {
        "sql_analytics",
        "risk_analysis",
        "web_research"
    }

    if not selected_agents:
        raise ValueError(
            "Supervisor selected no specialist agents."
        )

    invalid_agents = set(selected_agents) - valid_agents

    if invalid_agents:
        raise ValueError(
            f"Unsupported specialist agents: {invalid_agents}"
        )

    return [
        Send(
            "specialist_worker",
            {
                "user_query": state["user_query"],
                "current_agent": agent
            }
        )
        for agent in selected_agents
    ]

def specialist_worker(state: FinancialRiskState):
    """Execute the specialist assigned to this worker."""

    agent = state["current_agent"]
    query = state["user_query"]

    print(f"\n========== {agent.upper()} NODE ==========")

    if agent == "sql_analytics":
        result = run_sql_analytics(query)

        return {
            "sql_results": result["results"]
        }

    elif agent == "risk_analysis":
        result = run_risk_analysis(query)

        return {
            "risk_results": result["results"]
        }

    elif agent == "web_research":
        result = run_web_research(query)

        return {
            "web_results": result["results"]
        }

    raise ValueError(
        f"Unknown specialist agent: {agent}"
    )

def report_generation_node(state: FinancialRiskState):
    """Generate the final report from available agent results."""

    print("\n========== REPORT GENERATION NODE ==========")

    result = run_report_generation(state)

    return {
        "final_response": result["report"]
    }

def build_graph():
    """Build and compile the parallel financial risk workflow."""

    workflow = StateGraph(FinancialRiskState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("specialist_worker", specialist_worker)
    workflow.add_node(
        "report_generation",
        report_generation_node
    )

    workflow.add_edge(START, "supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        dispatch_workers
    )

    workflow.add_edge(
        "specialist_worker",
        "report_generation"
    )

    workflow.add_edge("report_generation", END)

    return workflow.compile()

if __name__ == "__main__":

    app = build_graph()

    user_query = (
        "Analyze our loan portfolio, calculate expected credit "
        "loss, and compare the findings with current RBI "
        "credit risk guidelines."
    )

    result = app.invoke({
        "user_query": user_query,
        "task_type": None,
        "current_agent": None,
        "sql_results": None,
        "risk_results": None,
        "web_results": None,
        "final_response": None,
        "errors": []
    })

    print("\n========== WORKFLOW RESULT ==========")
    print("User Query:", result.get("user_query"))
    print("Selected Agents:", result.get("task_type"))
    print("SQL Results:", result.get("sql_results"))
    print("Risk Results:", result.get("risk_results"))
    print("Web Results:", result.get("web_results"))

    print("\nFinal Report:")
    print(result.get("final_response"))