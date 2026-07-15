from langchain_core.messages import AIMessage
def get_agent_response(response_state):
    messages = response_state.get("messages", [])

    final_answer = None
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and not msg.tool_calls and msg.content:
            final_answer = msg.content
            break
            
    return final_answer