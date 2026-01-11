"""Routing logic for conditional edges."""
from state import AgentState


def route_next(state: AgentState) -> str:
    """Route to the next agent based on state."""
    return state.get("next_agent", "end")


def should_summarize(state: AgentState) -> str:
    """Determine if summarization is needed before planning.
    
    Returns:
        "summarizer" if summarization is needed, "planner" otherwise.
    """
    messages = state.get("messages", [])
    summary = state.get("summary", "")
    
    # If more than 5 messages and no summary exists, summarize first
    if len(messages) > 5 and not summary:
        return "summarizer"
    else:
        return "planner"
