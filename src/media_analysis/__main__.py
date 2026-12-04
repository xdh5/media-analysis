"""启动媒体分析 MCP。"""


def main():
    """通过标准输入输出提供工具。"""
    from .server import mcp
    mcp.run()


if __name__ == "__main__":
    main()
