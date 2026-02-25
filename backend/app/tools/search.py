from langchain_community.tools.tavily_search import TavilySearchResults
from app.core.config import settings

def get_search_tool():
    """
    Returns a configured Tavily search tool.
    """
    if not settings.TAVILY_API_KEY:
        print("Warning: TAVILY_API_KEY not set.")
        return None
        
    return TavilySearchResults(
        tavily_api_key=settings.TAVILY_API_KEY,
        max_results=3
    )

def search_company(company_name: str):
    """
    Searches for a company to verify its existence.
    """
    tool = get_search_tool()
    if not tool:
        return "Search unavailable"
        
    try:
        results = tool.invoke(f"Does the company '{company_name}' exist? What do they do?")
        return results
    except Exception as e:
        return f"Search failed: {e}"
