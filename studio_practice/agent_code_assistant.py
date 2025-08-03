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
You a a code assistant that helps users with their coding tasks.
"""
    )
    return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}


# Graph
builder = StateGraph(AgentState, input=MessagesState, output=MessagesState)

# Define nodes: these do the work
builder.add_node("code_assistant", assistant)

builder.add_edge(START, "code_assistant")

# Define edges: these determine how the control flow moves

builder.add_edge("code_assistant", END)


graph = builder.compile()
