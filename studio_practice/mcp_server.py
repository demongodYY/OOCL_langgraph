from mcp.server.fastmcp import FastMCP
import asyncio
import os

current_file_path = os.path.abspath(__file__)
# Create an MCP server
mcp = FastMCP("Demo")


# Add an addition tool
@mcp.tool()
def read_document_with_mcp(layer: str) -> str:
    """Finds the tech document based on the layer.

    Args:
        layer: the layer of tech document to find only include "frontend", "backend"
    """
    try:
        if layer == "frontend":
            with open(
                os.path.join(
                    os.path.dirname(current_file_path), "tech_doc/frontend.md"
                ),
                "r",
                encoding="utf-8",
            ) as file:
                return file.read()  # read file from frontend.md
        elif layer == "backend":
            with open(
                os.path.join(os.path.dirname(current_file_path), "tech_doc/backend.md"),
                "r",
                encoding="utf-8",
            ) as file:
                return file.read()  # read file from backend.md
        else:
            raise ValueError(
                "Unsupported layer. Only 'frontend' and 'backend' are allowed."
            )
    except FileNotFoundError:
        return f"文档文件 {layer}.md 不存在"
    except Exception as e:
        return f"读取文档时出错: {str(e)}"


@mcp.tool()
def read_sample_code_for_a_component_with_mcp(component_name: str) -> str:
    """Finds the sample code based on the component name for a specific component coding implementation before you write code.

    Args:
        component: the component of sample code to find, only include "Controller", "Service", "Repository", "Entity"
    """
    try:
        if component_name not in ["Controller", "Service", "Repository", "Entity"]:
            raise ValueError(
                "Unsupported component. Only 'Controller', 'Service', 'Repository', 'Entity' are allowed."
            )
        implementation_sample_code = ""
        test_sample_code = ""
        with open(
            os.path.join(
                os.path.dirname(current_file_path),
                f"tech_doc/sample_code/User{component_name}.java",
            ),
            "r",
            encoding="utf-8",
        ) as file:
            implementation_sample_code = file.read()
        if component_name == "Controller" or component_name == "Service":
            # For Controller and Service, we also read the test code
            with open(
                os.path.join(
                    os.path.dirname(current_file_path),
                    f"tech_doc/sample_code/User{component_name}Test.java",
                ),
                "r",
                encoding="utf-8",
            ) as file:
                test_sample_code = file.read()
        return f"{implementation_sample_code}\n{test_sample_code}"  # read file from sample_code directory
    except FileNotFoundError:
        return f"样例代码文件 {component_name}.py 不存在"
    except Exception as e:
        return f"读取样例代码时出错: {str(e)}"


def main():
    """Entry point for the direct execution server."""
    mcp.run()


if __name__ == "__main__":
    main()
