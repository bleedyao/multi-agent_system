"""Graph builder for the multi-agent workflow."""
from langgraph.graph import StateGraph, START, END
from state import AgentState
from agents import summarizer_agent, planner_agent, responder_agent, tool_node
from router import route_next, should_summarize


def build_graph():
    """Build and compile the LangGraph workflow.
    
    Returns:
        Compiled LangGraph application.
    """
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("summarizer", summarizer_agent)
    workflow.add_node("planner", planner_agent)
    workflow.add_node("responder", responder_agent)
    workflow.add_node("tools", tool_node)  # Use ToolNode for automatic tool execution

    # Entry point: conditional routing based on whether summarization is needed
    workflow.add_conditional_edges(
        START,
        should_summarize,
        {
            "summarizer": "summarizer",
            "planner": "planner"
        }
    )

    # After summarizer, go to planner
    workflow.add_edge("summarizer", "planner")
    
    # Planner routes to either tools or responder
    workflow.add_conditional_edges(
        "planner",
        route_next,
        {
            "tools": "tools",
            "responder": "responder",
            "end": END
        }
    )
    
    # After tools, go to responder
    workflow.add_edge("tools", "responder")
    
    # Responder ends the workflow
    workflow.add_edge("responder", END)

    return workflow.compile()
