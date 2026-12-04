"""启动媒体分析 MCP。"""


def main():
    """通过标准输入输出运行 FastMCP 服务。"""
    from .mcp.server import mcp

    mcp.run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()
