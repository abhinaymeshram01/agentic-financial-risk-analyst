from langchain_tavily import TavilySearch
from config.settings import settings
from config.llm import get_llm
import inspect
import requests
from langchain_tavily._utilities import TavilySearchAPIWrapper, TAVILY_API_URL

class TimeoutTavilySearchAPIWrapper(TavilySearchAPIWrapper):
    """Tavily API wrapper with an explicit HTTP timeout."""

    def raw_results(self, *args, **kwargs):
        bound = inspect.signature(
            TavilySearchAPIWrapper.raw_results
        ).bind(self, *args, **kwargs)

        bound.apply_defaults()

        params = {
            key: value
            for key, value in bound.arguments.items()
            if key != "self" and value is not None
        }

        headers = {
            "Authorization": (
                f"Bearer {self.tavily_api_key.get_secret_value()}"
            ),
            "Content-Type": "application/json",
            "X-Client-Source": "langchain-tavily",
        }

        base_url = self.api_base_url or TAVILY_API_URL

        response = requests.post(
            f"{base_url}/search",
            json=params,
            headers=headers,
            timeout=30
        )

        if response.status_code != 200:
            detail = response.json().get("detail", {})
            error_message = (
                detail.get("error")
                if isinstance(detail, dict)
                else "Unknown error"
            )
            raise ValueError(
                f"Error {response.status_code}: {error_message}"
            )

        return response.json()

def get_search_tool():
    """Initialize the Tavily Web search tool"""

    if not settings.TAVILY_API_KEY:
        raise ValueError(
            "TAVILY_API_KEY is not set. Please set it in your environment variables."
        )

    api_wrapper = TimeoutTavilySearchAPIWrapper(
        tavily_api_key=settings.TAVILY_API_KEY
    )
    
    return TavilySearch(
        api_wrapper=api_wrapper,
        max_results=5,
        topics="general",
        search_depth="advanced",
    )

def search_web(query: str) -> list[dict]:
    """Search the web and return relevent results."""

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    search_tool = get_search_tool()

    regulatory_keywords = [
        "rbi", "regulation", "regulatory",
        "guidelines", "basel", "compliance"
    ]

    is_regulatory = any(
        keyword in query.lower()
        for keyword in regulatory_keywords
    )

    search_args = {"query": query}

    if is_regulatory:
        search_args["include_domains"] = [
            "rbi.org.in",
            "bis.org",
            "fsb.org"
        ]

    results = search_tool.invoke(search_args)

    if isinstance(results, dict):
        results = results.get("results", [])

    print(f"Retrieved {len(results)} web search results.")

    return results

def summarize_search_results(query: str,search_results: list[dict]) -> dict:
    """Summarize web search results using Gemini."""

    if not search_results:
        return {
            "summary": "No relevant web sources were found.",
            "sources": []
        }

    sources = []
    context_parts = []

    for result in search_results:
        title = result.get("title", "Untitled")
        url = result.get("url", "")
        content = result.get("content", "")
        score = result.get("score")

        document_status = (
            "DRAFT"
            if "draft" in title.lower()
            else "UNVERIFIED"
        )

        context_parts.append(
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Document Status: {document_status}\n"
            f"Search Relevance Score: {score}\n"
            f"Content: {content}"
        )

        sources.append({
            "title": title,
            "url": url,
            "score": score,
            "document_status": document_status,
            "publication_date": None
        })

    context = "\n\n".join(context_parts)

    llm = get_llm()

    prompt = f"""
You are a financial web research analyst.

Answer the user's question using ONLY the supplied search results.

Rules:
1. Use ONLY the supplied search results.
2. Never invent facts, figures, dates, or sources.
3. Clearly distinguish facts from interpretation.
4. Explicitly identify draft documents as drafts.
5. Never describe a draft proposal as an enacted regulation.
6. Do not assume a document is currently in force merely because it says "immediate effect".
7. If publication or effective dates are unavailable, say they could not be verified.
8. Highlight conflicting, outdated, or incomplete information.
9. Cite claims using the supplied source titles.
10. Do not treat search relevance scores as evidence of factual accuracy.
11. UNVERIFIED means regulatory status has not been established.
12. Never interpret UNVERIFIED as FINAL, APPROVED, or IN FORCE.
13. Only claim a regulation is currently in force when the supplied evidence explicitly establishes that status.

SEARCH RESULTS:
{context}

USER QUESTION:
{query}

Write a clear, evidence-based research summary.
"""

    response = llm.invoke(prompt)

    # Normalize Gemini response content.
    if isinstance(response.content, str):
        summary = response.content

    elif isinstance(response.content, list):
        summary = "\n".join(
            block["text"]
            for block in response.content
            if isinstance(block, dict)
            and block.get("type") == "text"
            and block.get("text")
        )

    else:
        summary = str(response.content)

    return {
        "summary": summary,
        "sources": sources
    }

def run_web_research(user_query: str) -> dict:
    """Execute the complete webresearch workflow"""

    if not user_query.strip():
        raise ValueError("User query cannot be empty.")

    search_results = search_web(user_query)

    research = summarize_search_results(
        query=user_query,
        search_results= search_results
    )

    return {
        "agent": "web_research",
        "query": user_query,
        "results": research
    }

if __name__ == "__main__":

    query = "What are the latest RBI guidelines on credit risk management?"
    print("\n========== WEB RESEARCH TEST ==========")
    result = run_web_research(query)
    print("\nResearch Summary:")
    print(result["results"]["summary"])
    print("\nSources:")
    for source in result["results"]["sources"]:
        print(f"\nTitle: {source['title']}")
        print(f"URL: {source['url']}")
        print(f"Status: {source['document_status']}")
        print(f"Publication Date: {source['publication_date']}")
        print(f"Relevance Score: {source['score']}")
    print("\n========== TEST COMPLETED ==========")