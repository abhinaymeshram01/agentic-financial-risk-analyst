from workflows.supervisor import classify_query

test_queries = [
    "Show me the total outstanding loan amount.",
    "Calculate expected credit loss for the portfolio.",
    "Summarize the uploaded financial policy document.",
    "Research the latest RBI Credit risk guidelines.",
    "Generate a complete financial risk report."
]

print("\n========== SUPERVISOR CLASSIFICATION ==========")

for query in test_queries:
    category = classify_query(query)

    print(f"\nQuery: {query}")
    print(f"Selected Agent: {category}")