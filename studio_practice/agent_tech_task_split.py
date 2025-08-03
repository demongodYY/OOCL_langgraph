from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
import asyncio


from langgraph.graph import START, StateGraph, MessagesState, END
from langgraph.prebuilt import tools_condition, ToolNode
from langchain_mcp_adapters.client import MultiServerMCPClient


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
task_split_agent_tools = []
task_split_agent_llm_with_tools = None


async def initialize_tools():
    """初始化工具和LLM"""
    global task_split_agent_tools, task_split_agent_llm_with_tools

    # 获取MCP工具
    mcp_tools = await client.get_tools()

    # 合并工具列表
    task_split_agent_tools = mcp_tools
    print(f"📦 总工具数量: {len(task_split_agent_tools)}")

    # 定义LLM并绑定工具
    llm = ChatOpenAI(
        base_url="https://api.deepseek.com",
        model="deepseek-chat",
    )
    task_split_agent_llm_with_tools = llm.bind_tools(task_split_agent_tools)

    return task_split_agent_tools, task_split_agent_llm_with_tools


# 同步初始化函数（用于langgraph dev）
def initialize_tools_sync():
    """同步版本的初始化函数"""
    global task_split_agent_tools, task_split_agent_llm_with_tools
    if not task_split_agent_tools:
        # try:
        task_split_agent_tools, task_split_agent_llm_with_tools = asyncio.run(
            initialize_tools()
        )
        # except Exception as e:
        #     print(f"❌ 初始化工具失败: {e}")
    return task_split_agent_tools, task_split_agent_llm_with_tools


# 初始化工具
initialize_tools_sync()


# Node
def assistant(state: MessagesState):
    sys_msg = SystemMessage(
        content="""
You are an assistant that helps users to split their coding tasks.
"""
    )
    return {
        "messages": [
            task_split_agent_llm_with_tools.invoke([sys_msg] + state["messages"])
        ]
    }


# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)

# Define edges: these determine how the control flow moves
builder.add_edge(START, "assistant")

builder.add_edge("assistant", END)


graph = builder.compile()
