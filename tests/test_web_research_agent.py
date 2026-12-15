from unittest.mock import patch
import pytest
from agents.web_research_agent import search_web,summarize_search_results,run_web_research


def test_empty_search_query():
    with pytest.raises(ValueError):
        search_web("")


def test_empty_research_query():
    with pytest.raises(ValueError):
        run_web_research("")


@patch("agents.web_research_agent.get_search_tool")
def test_search_web(mock_tool):
    mock_tool.return_value.invoke.return_value = [
        {
            "title": "RBI Guidelines",
            "url": "https://rbi.org.in/test",
            "content": "Credit risk guidelines",
            "score": 0.9
        }
    ]

    results = search_web("RBI credit risk guidelines")

    assert len(results) == 1
    assert results[0]["title"] == "RBI Guidelines"


@patch("agents.web_research_agent.get_llm")
def test_summarize_search_results(mock_llm):
    mock_llm.return_value.invoke.return_value.content = (
        "RBI has issued draft credit risk guidelines."
    )

    results = [
        {
            "title": "Draft RBI Guidelines",
            "url": "https://rbi.org.in/test",
            "content": "Sample regulatory text",
            "score": 0.9
        }
    ]

    output = summarize_search_results(
        "Explain RBI guidelines",
        results
    )

    assert isinstance(output["summary"], str)
    assert output["sources"][0]["document_status"] == "DRAFT"
    assert output["sources"][0]["publication_date"] is None


@patch("agents.web_research_agent.get_search_tool")
def test_search_web_api_failure(mock_tool):
    mock_tool.return_value.invoke.side_effect = Exception(
        "Tavily API unavailable"
    )

    with pytest.raises(Exception, match="Tavily API unavailable"):
        search_web("RBI credit risk guidelines")


def test_empty_search_results():
    output = summarize_search_results(
        "RBI guidelines",
        []
    )

    assert output["summary"] == "No relevant web sources were found."
    assert output["sources"] == []
