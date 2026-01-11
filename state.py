"""State definition for the multi-agent system."""
from typing import Annotated, Sequence, TypedDict, Literal
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State structure for the agent workflow."""
    messages: Annotated[Sequence[dict], add_messages]
    summary: str
    next_agent: Literal["summarizer", "planner", "responder", "tools", "end"]
    tool_calls: list
    needs_summary: bool
    tool_responses: list  # Store tool execution results
