"""Main program for running multi-turn conversations."""
from graph_builder import build_graph
from memory import load_memory, save_memory
from state import AgentState
from agents import get_message_role, get_message_content

import os, getpass

def _set_env(var: str):
    if not os.environ.get(var):
        os.environ[var] = getpass.getpass(f"{var}: ")

_set_env("DEEPSEEK_API_KEY")
_set_env("DEEPSEEK_BASE_URL")
_set_env("LANGSMITH_TRACING")
_set_env("LANGSMITH_ENDPOINT")
_set_env("LANGSMITH_API_KEY")
_set_env("LANGSMITH_PROJECT")
_set_env("OPENAI_API_KEY")


def run_conversation():
    """Run the interactive conversation loop."""
    print("=" * 60)
    print("Multi-Agent Conversation System")
    print("Type 'quit' or 'exit' to end the conversation")
    print("=" * 60)
    print()
    
    # Build the graph
    app = build_graph()
    
    # Load previous memory
    memory = load_memory()
    messages = memory.get("messages", [])
    summary = memory.get("summary", "")
    
    if messages:
        print(f"Loaded {len(messages)} previous messages from memory.")
        if summary:
            print(f"Previous summary: {summary[:100]}...")
        print()

    while True:
        try:
            user_input = input("User: ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ["quit", "exit", "q"]:
                print("\nGoodbye!")
                break

            # Add user message
            messages.append({"role": "user", "content": user_input})

            # Prepare inputs
            inputs: AgentState = {
                "messages": messages,
                "summary": summary,
                "next_agent": "",
                "tool_calls": [],
                "needs_summary": len(messages) > 5 and not summary,
                "tool_responses": []
            }

            # Run the graph
            print("\n[Processing...]")
            result = app.invoke(inputs)

            # Extract assistant reply
            assistant_reply = None
            if result.get("messages"):
                # Find the last assistant message
                for msg in reversed(result["messages"]):
                    role = get_message_role(msg)
                    if role == "assistant":
                        assistant_reply = get_message_content(msg)
                        break
            
            if assistant_reply:
                print(f"\nAssistant: {assistant_reply}\n")
                # Add assistant reply to messages
                messages.append({"role": "assistant", "content": assistant_reply})
            else:
                print("\n[No response generated]\n")

            # Update summary if available
            if result.get("summary"):
                summary = result["summary"]
                print(f"[Summary updated: {summary[:80]}...]\n")

            # Persist memory
            save_memory(messages, summary)

        except KeyboardInterrupt:
            print("\n\nInterrupted. Saving conversation...")
            save_memory(messages, summary)
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Please try again.\n")


if __name__ == "__main__":
    run_conversation()
