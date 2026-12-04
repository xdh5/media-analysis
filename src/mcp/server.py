"""注册抖音研究和四个平台热点工具。"""

from fastmcp import FastMCP


mcp = FastMCP(
    "media-analysis",
    instructions="管理抖音研究作者，获取指定作者的作品，并查询抖音、快手、B站、知乎热点。"
    "多站点下载使用 analysis_download_video，只下载并返回本地视频，不转写、不入库。"
    "本地视频转写使用 analysis_transcribe_video，返回识别原文和校对要求；"
    "宿主阅读全文修正错别字和标点，再用同一工具提交转写记录路径及完整校对文字保存，不重新识别。"
    "按作者获取原文使用 analysis_start_collection，保存研究素材并返回实际数量和失败明细。"
    "读取自己抖音账号的作品和原始指标使用 analysis_start_douyin_analysis，"
    "使用 DY_CREATOR_COOKIES 当前登录账号的真实授权，只返回作品和原始指标。"
    "后台任务按返回标识用 analysis_get_task 查询。"
    "作者风格蒸馏使用本服务的准备、方法参考和档案管理工具，由宿主阅读样本、分析并提交结果。"
    "蒸馏报告、风格档案、写作技能和默认作者只保存在本地data/author-styles/。"
    "研究仅提供素材和数据；正文、风格判断和热点筛选由宿主完成，不调用生成模型。"
    "四个平台热点工具分别返回真实榜单、来源和采集时间，平台缺失数据不能视为共同热点。",
)

# 工具模块接收当前服务实例，通过装饰器完成注册。
from .tools import authors, media, author_styles, hotspots


for module in (authors, media, author_styles, hotspots):
    module.register_tools(mcp)


def main():
    """通过标准输入输出启动媒体分析工具。"""
    mcp.run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()
