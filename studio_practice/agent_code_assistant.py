from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
import asyncio


from langgraph.graph import START, StateGraph, MessagesState, END
from langgraph.prebuilt import tools_condition, ToolNode
from langchain_mcp_adapters.client import MultiServerMCPClient
from agent_tech_task_split import (
    graph as tech_split_agent,
)


# 创建MCP客户端
def create_mcp_client():
    """创建MCP客户端"""
    try:
        client = MultiServerMCPClient(
            {
                "read_arch_doc": {
                    "command": "python",
                    "args": ["mcp_server.py"],
                    "transport": "stdio",
                }
            }
        )
        print("✅ MCP客户端创建成功")
        return client
    except Exception as e:
        print(f"❌ 创建MCP客户端失败: {e}")
        print("💡 这可能是由于事件循环冲突导致的，但不会影响基本功能")
        return None


client = create_mcp_client()


# 全局变量存储工具和LLM
tools = []
llm_with_tools = None
llm = None


async def initialize_tools():
    """初始化工具和LLM"""
    global tools, llm_with_tools, llm

    # 获取MCP工具
    mcp_tools = await client.get_tools()

    # 合并工具列表
    tools = mcp_tools
    print(f"📦 总工具数量: {len(tools)}")

    # 定义LLM并绑定工具
    llm = ChatOpenAI(
        base_url="https://api.deepseek.com",
        model="deepseek-chat",
    )
    llm_with_tools = llm.bind_tools(tools)

    return tools, llm_with_tools, llm


# 同步初始化函数（用于langgraph dev）
def initialize_tools_sync():
    """同步版本的初始化函数"""
    global tools, llm_with_tools, llm
    if not tools:
        # try:
        tools, llm_with_tools, llm = asyncio.run(initialize_tools())
        # except Exception as e:
        #     print(f"❌ 初始化工具失败: {e}")
    return tools, llm_with_tools, llm


# 初始化工具
initialize_tools_sync()


class AgentState(MessagesState):
    implementation_strategy: str
    intention: str


# Node
def assistant(state: AgentState):
    sys_msg = SystemMessage(
        content="""
You will act as a senior [Frontend/Backend] Web Programmer. 
Your mission is to generate testing and implementation code for specific component based on user story.

Rule:
- You can only generate single component code at once, if the user asked for multiple components, you should ask them to provide one by one.
- You should know the components implementation strategy based on the user story before, if not, you should ask the user split the user story into multiple components first. 
- You can only generate code, but not answer other questions.
- Split testing code and implementation code into two parts, and return them separately.
- The code be generated should be based on the sample code provided in the knowledge base.
- Only call one tool once for the implementation code, because only need implementation one component at once.
"""
    )
    return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}


def intention_node(state: AgentState):
    sys_msg = SystemMessage(
        content="""
You should classify the user intention based on the user input message.
Intention:
- generate_code: Generate code based on the implementation strategy.
- split_task: Generate implementation strategy and split the user story into multiple components. If user input a user story, you should generate the implementation strategy and split the user story into multiple components.
- other: Other intentions, such as asking questions or providing feedback.

Must only output the intention (generate_code, split_task, other), do not return any other information.
"""
    )
    resp = llm.invoke([sys_msg] + [state["messages"][-1]])
    intention = resp.content
    return {"intention": intention}


async def tech_split_node(state: AgentState):
    messages = await tech_split_agent.ainvoke({"messages": state["messages"]})
    last_message = messages["messages"][-1]
    return {"messages": [last_message], "implementation_strategy": [last_message]}


def refuse_node(state: AgentState):
    sys_msg = SystemMessage(
        content="""
You should refuse the user request politely, and ask them to provide a user story or split the user story into multiple components.
The response should be concise and clear. Less than 50 words.
"""
    )
    return {"messages": [llm.invoke(state["messages"] + [sys_msg])]}


def tool_count_node(state: AgentState):
    # Increment the tool call count
    return {"tool_call_num": state["tool_call_num"] + 1}


def intention_router(state: AgentState):
    intention = state["intention"].strip().lower()
    if "generate_code" in intention:
        if state.get("implementation_strategy") in [None, ""]:
            return "refuse"
        return "assistant"
    elif "split_task" in intention:
        return "tech_split"
    else:
        return "refuse"


def should_continue(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    # If there is no function call, then we finish
    if not last_message.tool_calls:
        return "end"
    # Otherwise if there is, we continue
    else:
        return "continue"


# Graph
builder = StateGraph(AgentState, input=MessagesState, output=MessagesState)

# Define nodes: these do the work
builder.add_node("intention", intention_node)
builder.add_node("assistant", assistant)
builder.add_node("tech_split", tech_split_node)
builder.add_node("refuse", refuse_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "intention")

# Define edges: these determine how the control flow moves
builder.add_conditional_edges(
    "intention",
    intention_router,
    {
        "assistant": "assistant",
        "tech_split": "tech_split",
        "refuse": "refuse",
    },
)
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")
builder.add_edge("tech_split", END)
builder.add_edge("refuse", END)


graph = builder.compile()
