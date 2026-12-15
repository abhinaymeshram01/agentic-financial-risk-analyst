import json
from agents.risk_analysis_agent import run_risk_analysis

queries = [
    "Calculate expected loss for the portfolio.",
    "Show expected loss by loan type.",
    "Run stress scenario analysis.",
    "Generate a complete risk summary."
]

print("\n========== RISK ANALYSIS AGENT TEST ==========")

for query in queries:

    print(f"\nQuery: {query}")

    result = run_risk_analysis(query)

    print("Agent:", result["agent"])
    print("Results:")
    print(json.dumps(result["results"], indent=4, default=str))