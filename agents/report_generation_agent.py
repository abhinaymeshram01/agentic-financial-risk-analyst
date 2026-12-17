from config.llm import get_llm


def build_report_context(state: dict) -> str:
    """Collect specialist results and accurately report execution status."""

    sections = {
        "SQL ANALYTICS": ("sql_analytics", state.get("sql_results")),
        "RISK ANALYSIS": ("risk_analysis", state.get("risk_results")),
        "WEB RESEARCH": ("web_research", state.get("web_results")),
    }

    selected_agents = state.get("task_type")

    context = []

    for section, (agent_name, results) in sections.items():
        context.append(f"\n### {section}")

        if selected_agents is None:
            context.append(
                "Execution status unavailable. No results recorded."
            )

        elif agent_name not in selected_agents:
            context.append(
                "This agent was not selected by the supervisor "
                "and was not executed."
            )

        elif not results:
            context.append(
                "This agent was selected and executed, "
                "but returned no results."
            )

        else:
            context.append(str(results))

    return "\n".join(context)

def generate_risk_report(state: dict) -> dict:
    """Generate a structured financial risk report."""

    user_query = state.get("user_query", "")
    context = build_report_context(state)

    prompt = f"""
You are a professional financial risk analyst.

Prepare a structured financial risk report based ONLY on the
information provided below.

USER QUERY:
{user_query}

SPECIALIST AGENT RESULTS:
{context}

REPORT STRUCTURE:

1. Executive Summary
2. Portfolio Analytics
3. Credit Risk Assessment
4. External Research Findings
5. Key Risks and Observations
6. Data Limitations and Missing Evidence
7. Conclusion

STRICT RULES:
- Never invent financial figures, facts, dates, or regulatory requirements.
- The portfolio database contains SYNTHETIC data generated for this project.
- Explicitly disclose that all portfolio metrics and ECL calculations
  are based on synthetic data.
- Never describe synthetic portfolio results as real bank data.
- Clearly distinguish database calculations from assumptions and interpretations.
- Do not describe draft regulations as enacted regulations.
- Do not claim a source is verified or currently in force without evidence.
- Clearly distinguish agents that were not selected from agents
  that were selected but returned no results.
- Never claim an agent executed if it was not selected by the supervisor.
- Preserve the execution status provided in SPECIALIST AGENT RESULTS.
- Distinguish facts from interpretations.
- Use Indian Rupees (INR) for monetary values when applicable.
- Do not present illustrative stress scenarios as actual forecasts.
- Do not invent a reporting date. If unavailable, state that the
  evaluation date was not provided.
- Never make regulatory compliance conclusions using UNVERIFIED sources.
- Never describe unverified search results as confirmed RBI requirements.
- Do not identify compliance gaps unless verified regulatory
  requirements and corresponding portfolio evidence are available.
- Clearly label external research as preliminary when source status
  or publication dates cannot be verified.
- Never describe illustrative ECL calculations as regulatory
  provisioning requirements.
- Do not infer that missing agent results indicate actual
  operational or compliance deficiencies.
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    report = response.content

    if isinstance(report, list):
        report = "\n".join(
            block["text"]
            for block in report
            if isinstance(block, dict)
            and block.get("type") == "text"
            and block.get("text")
        )

    return {
        "agent": "report_generation",
        "query": user_query,
        "report": report
    }

def run_report_generation(state: dict) -> dict:
    """Run the report generation agent."""

    return generate_risk_report(state)