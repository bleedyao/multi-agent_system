"""Agent node definitions for the multi-agent system."""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from tools import search_tool, database_query_tool
from state import AgentState
import os

# Initialize LLM
llm = ChatOpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    base_url=os.environ.get("DEEPSEEK_BASE_URL"),
    model="deepseek-chat",
    temperature=0)
# Tool list
tools = [search_tool, database_query_tool]
tool_node = ToolNode(tools)


def get_message_role(msg):
    """Extract role from message (dict or LangChain message object)."""
    if isinstance(msg, dict):
        return msg.get("role", "unknown")
    # LangChain message objects use type attribute
    if hasattr(msg, 'type'):
        msg_type = msg.type
        # Map LangChain types to our role names
        type_map = {
            "human": "user",
            "ai": "assistant",
            "tool": "tool",
            "system": "system"
        }
        return type_map.get(msg_type, msg_type)
    # Fallback: use class name
    class_name = msg.__class__.__name__
    if "Human" in class_name:
        return "user"
    elif "AI" in class_name:
        return "assistant"
    elif "Tool" in class_name:
        return "tool"
    elif "System" in class_name:
        return "system"
    return "unknown"


def get_message_content(msg):
    """Extract content from message (dict or LangChain message object)."""
    if isinstance(msg, dict):
        return msg.get("content", "")
    # LangChain message objects have content attribute
    if hasattr(msg, 'content'):
        return msg.content
    return ""


# === Summarizer Agent ===
def summarizer_agent(state: AgentState) -> dict:
    """Summarize the conversation history."""
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a conversation summarizer. Summarize the entire chat history concisely, "
         "focusing on key topics, user intent, and important context. Keep it brief but informative."),
        ("user", "Chat history:\n{history}")
    ])
    chain = prompt | llm
    
    # Extract message content
    history_parts = []
    for msg in state["messages"]:
        role = get_message_role(msg)
        content = get_message_content(msg)
        history_parts.append(f"{role.capitalize()}: {content}")
    
    history = "\n".join(history_parts)
    summary = chain.invoke({"history": history}).content
    
    return {
        "summary": summary,
        "next_agent": "planner"
    }


# === Planner Agent ===
def planner_agent(state: AgentState) -> dict:
    """Decide the next action based on summary and latest message."""
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a planning agent. Based on the conversation summary and the latest user message, "
         "decide what action to take next. If the user asks for information that requires external tools "
         "(like web search or database query), use the appropriate tools. Otherwise, proceed to generate a response."),
        ("user", "Conversation Summary: {summary}\n\nLatest user message: {latest}")
    ])
    chain = prompt | llm.bind_tools(tools)
    
    latest_msg = get_message_content(state["messages"][-1])
    response = chain.invoke({
        "summary": state.get("summary", ""),
        "latest": latest_msg
    })
    
    # Check if tool calls are needed
    has_tool_calls = hasattr(response, 'tool_calls') and response.tool_calls
    
    if has_tool_calls:
        # Return the message with tool calls - ToolNode will handle execution
        return {
            "messages": [response],
            "next_agent": "tools"
        }
    else:
        # No tools needed, go directly to responder
        # Don't add planner's response as it's just for planning
        return {
            "next_agent": "responder"
        }


# === Responder Agent ===
def responder_agent(state: AgentState) -> dict:
    """Generate final response to the user."""
    summary = state.get("summary", "")
    messages = state.get("messages", [])
    
    # Build context from summary
    context_parts = []
    if summary:
        context_parts.append(f"Conversation Summary: {summary}")
    
    # Extract tool results from messages (ToolNode adds them as tool messages)
    tool_results = []
    for msg in messages:
        role = get_message_role(msg)
        if role == "tool":
            content = get_message_content(msg)
            tool_results.append(content)
    
    if tool_results:
        tool_info = "\n".join([f"- {r}" for r in tool_results])
        context_parts.append(f"Tool Results:\n{tool_info}")
    
    context = "\n\n".join(context_parts) if context_parts else "No previous context."
    
    # Get the latest user message
    latest_user_msg = ""
    for msg in reversed(messages):
        role = get_message_role(msg)
        if role == "user":
            latest_user_msg = get_message_content(msg)
            break
    
    if not latest_user_msg and messages:
        # Fallback: get content from last message
        latest_user_msg = get_message_content(messages[-1])
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant. Use the conversation summary and any tool results "
         "to provide a natural, helpful response to the user. Be concise and relevant."),
        ("user", "{context}\n\nUser's latest message: {latest}")
    ])
    chain = prompt | llm
    
    reply = chain.invoke({
        "context": context,
        "latest": latest_user_msg
    }).content
    
    return {
        "messages": [{"role": "assistant", "content": reply}],
        "next_agent": "end"
    }


# === Tool Execution Node ===
# Use ToolNode for automatic tool execution
# This will be set up in graph_builder.py
