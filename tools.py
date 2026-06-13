"""
Tools — External capabilities the agent can use.

We use Tavily for real web search. If no API key is set,
we fall back to a mock search so the demo still works.
"""

import os
from langchain_core.tools import tool


def _get_search_fn():
    if os.getenv("TAVILY_API_KEY"):
        from tavily import TavilyClient

        client = TavilyClient()

        def live_search(query: str, max_results: int = 5) -> list[dict]:
            response = client.search(query, max_results=max_results)
            return [
                {"title": r["title"], "url": r["url"], "content": r["content"]}
                for r in response["results"]
            ]

        return live_search

    def mock_search(query: str, max_results: int = 5) -> list[dict]:
        return [
            {
                "title": f"Result for: {query}",
                "url": f"https://example.com/{query.replace(' ', '-')}",
                "content": (
                    f"Comprehensive information about {query}. "
                    f"This covers key aspects including definitions, "
                    f"applications, recent developments, and expert analysis. "
                    f"Multiple studies have shown significant findings in this area."
                ),
            }
        ]

    return mock_search


search_fn = _get_search_fn()


@tool
def web_search(query: str) -> list[dict]:
    """Search the web for information on a given query."""
    return search_fn(query)
