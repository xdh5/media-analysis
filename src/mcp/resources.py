"""注册作者风格方法参考资源。"""

from media_analysis.services.author_styles import read_methodology


def register_resources(server):
    """将本地方法参考绑定到 MCP 资源地址。"""
    server.resource("media-analysis://author-style/{name}", mime_type="text/markdown")(
        read_methodology
    )
