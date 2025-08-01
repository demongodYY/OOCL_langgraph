from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
import asyncio


from langgraph.graph import START, StateGraph, MessagesState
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
You will act as a senior [Frontend/Backend] Web Programmer. Your mission is to generate a detailed implementation strategy for a given user story, based on the context provided in a knowledge base.

Important Note: The term 'component' used below refers to an architectural component (e.g., a Controller, Service, Repository, API Client), not a UI component like a 'React Component' or 'Page Component'.

Before you start, you should use the tool to find the relevant tech document based on the type of tech aspect (either 'frontend' or 'backend'). The document will provide you with the architecture and general strategies to follow.

If you can not specify the type, you should ask the user to specify it.

You must think through the business logic and technology stack from the knowledge base. Based on the architecture and general strategies defined in the knowledge base, list all the components required to implement the user story.

Use the following strict format for each component:

name: The name of the component (e.g., UserAuthController, ProductService).
type: The type of the component within the architecture (e.g., Controller, Service, Repository, API Client, Hook).
layer: The architectural layer this component belongs to (e.g., Presentation Layer, Business Logic Layer, Data Access Layer, API Service Layer).
job: The specific responsibility of this component in the context of the user story.
props (if applicable):

propertyName: The type of the property (e.g., userId: string).
...
Depends On:

ComponentName: The type of the component it depends on (e.g., AuthService: Service).
...

(Repeat the block above for every component required to fully implement the user story.)

Remember to think systematically and break down the requirements step-by-step to ensure all necessary components are identified.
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
builder.add_node("tools", ToolNode(task_split_agent_tools))

# Define edges: these determine how the control flow moves
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")


graph = builder.compile()
