from typing import TypedDict, Optional, Any

class FinancialRiskState(TypedDict):
    user_query: str
    task_type: Optional[list[str]]
    current_agent: Optional[str]
    sql_results: Optional[dict[str, Any]]
    risk_results: Optional[dict[str, Any]]
    document_results: Optional[dict[str, Any]]
    web_results: Optional[dict[str, Any]]
    final_response: Optional[str]
    errors: list[str]

