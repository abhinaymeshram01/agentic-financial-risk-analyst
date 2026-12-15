import json
from agents.sql_analytics_agent import run_sql_analytics

queries = [
    "Show me the total portfolio outstanding amount.",
    "Show default rates by loan type.",
    "Show risk exposure by days past due."
]

print("\n========== SQL ANALYTICS AGENT TEST ==========")

for query in queries:

    print(f"\nQuery: {query}")

    result = run_sql_analytics(query)

    print("Agent:", result["agent"])
    print("Results:")
    print(json.dumps(result["results"], indent=4, default=str))