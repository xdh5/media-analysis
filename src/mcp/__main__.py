"""启动媒体分析 MCP 服务。"""


def main():
    """通过标准输入输出提供已注册工具。"""
    from .server import mcp

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
