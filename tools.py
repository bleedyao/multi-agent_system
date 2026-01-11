"""External tools (MCP-style simulation)."""
from langchain_core.tools import tool


@tool
def search_tool(query: str) -> str:
    """Simulate a web search tool. Use this to search for information on the internet.
    
    Args:
        query: The search query string.
    
    Returns:
        A simulated search result string.
    """
    # Simulate search results
    return f"Search result for '{query}': Based on simulated search, here is relevant information about {query}."


@tool
def database_query_tool(topic: str) -> str:
    """Simulate querying an internal knowledge base or database.
    
    Args:
        topic: The topic or query to search in the database.
    
    Returns:
        A simulated database query result string.
    """
    # Simulate database results
    return f"DB result about '{topic}': Retrieved information from internal knowledge base regarding {topic}."
