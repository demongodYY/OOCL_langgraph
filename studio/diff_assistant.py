from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI

from langgraph.graph import START, StateGraph, MessagesState, END

# Define LLM with bound tools
llm = ChatOpenAI(
    base_url="https://api.deepseek.com",
    model="deepseek-chat",
)


class AgentState(MessagesState):
    previous_code: str
    new_code: str


def extract_code_from_messages(state: AgentState):
    code_from_message = state["messages"][-1].content
    previous_code = state.get("previous_code", "")

    if previous_code:
        return {
            "previous_code": previous_code,
            "new_code": code_from_message,
        }
    else:
        return {
            "previous_code": code_from_message,
            "new_code": "",
        }


# Node
def assistant(state: AgentState):
    sys_msg = SystemMessage(
        content="You are a helpful assistant that can diff two pieces of code and write a git commit message based on the diff."
    )
    user_message = HumanMessage(
        content=f"""
Previous code:\n```{state['previous_code']}```

New code:\n```{state['new_code']}```
"""
    )
    return {"messages": [llm.invoke([sys_msg, user_message] + state["messages"])]}


def answer_without_diff(state: AgentState):
    ai_message = AIMessage(
        content="I received your code, please provide the next code snippet."
    )
    return {"messages": [ai_message]}


def update_previous_code(state: AgentState):
    return {"previous_code": state["new_code"], "new_code": ""}


def should_diff(state: AgentState):
    if state["new_code"] and state["previous_code"]:
        return True
    return False


# Build graph
builder = StateGraph(MessagesState, input=MessagesState, output=MessagesState)
builder.add_node("diff_assistant", assistant)
builder.add_node("answer_without_diff", answer_without_diff)
builder.add_node("update_previous_code", update_previous_code)
builder.add_node("extract_code_from_messages", extract_code_from_messages)

builder.add_edge(START, "extract_code_from_messages")
builder.add_conditional_edges(
    "extract_code_from_messages",
    should_diff,
    {True: "diff_assistant", False: "answer_without_diff"},
)
builder.add_edge("diff_assistant", "update_previous_code")
builder.add_edge("update_previous_code", END)
builder.add_edge("answer_without_diff", END)

# Compile graph
graph = builder.compile()
