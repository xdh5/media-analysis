"""注册抖音研究和四个平台热点工具。"""

from fastmcp import FastMCP


mcp = FastMCP(
    "media-analysis",
    instructions="用于复盘抖音、参考热点和学习优秀作品。"
    "提供抖音作品指标、抖音/快手/B站/知乎热点、视频下载与转写、作者风格存取。"
    "工具获取并保存资料；你负责分析、校对和写作。",
)

# 工具模块接收当前服务实例，通过装饰器完成注册。
from .tools import authors, media, author_styles, hotspots, douyin


for module in (authors, media, author_styles, hotspots, douyin):
    module.register_tools(mcp)


def main():
    """通过标准输入输出启动媒体分析工具。"""
    mcp.run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()
