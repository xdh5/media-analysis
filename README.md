# 🔎 Media Analysis

媒体采集与分析 MCP：管理研究作者、下载作品、转写音视频、查看热点、读取抖音指标，以及保存作者风格档案。作者和主题由你选择。

## ✨ 能做什么

| 能力 | 工具 |
| --- | --- |
| 管理作者名单 | `analysis_manage_authors` |
| 按作者获取作品并转写保存 | `analysis_start_collection` |
| 下载多平台视频 | `analysis_download_video` |
| 转写与保存校对结果 | `analysis_transcribe_video` |
| 读取自己抖音账号的作品指标 | `analysis_start_douyin_analysis` |
| 查询后台任务 | `analysis_get_task` |
| 准备作者风格样本 | `analysis_prepare_author_style` |
| 保存、读取风格档案与选择默认作者 | `analysis_manage_author_styles` |
| 读取随包提供的蒸馏方法 | `analysis_get_style_alchemy_reference` |
| 查询四个平台的热点 | `hotspots_get_douyin`、`hotspots_get_kuaishou`、`hotspots_get_bilibili`、`hotspots_get_zhihu` |

内容分析、错字校对和风格提炼由你的 Agent 完成，工具负责采集、校验与保存。

## 🚀 快速开始

```powershell
git clone https://github.com/xdh5/media-analysis.git
cd media-analysis
Copy-Item .env.example .env
docker build -t media-analysis .
```

需要转写时，在 `.env` 填写 `GROQ_API_KEY`。需要采集抖音作者作品时填写 `DY_COOKIES`；自己账号的创作者指标使用独立的 `DY_CREATOR_COOKIES`。四个平台的热点查询无需登录。

将以下 stdio 命令接入支持 MCP 的 Agent 客户端：

```powershell
docker run --rm -i --env-file .env -v "${PWD}/data:/app/data" -v "${PWD}/cache:/app/cache" media-analysis
```

也可以使用本机 Python 3.12 与 FFmpeg，通过 `uv sync --locked --no-editable` 安装，再以 `uv run --locked --no-editable python -m media_analysis` 启动。

## 💬 这样告诉 Agent

> 把这位作者加入研究名单，获取最近十条视频并转写。

> 查询抖音、快手、B站和知乎热点，找出共同关注的话题。

> 阅读我提供的作者样本，蒸馏写作风格并保存，以后可以继续读取。

## 📦 数据保存在本机

作者名单和研究原文存入 `data/analysis.sqlite`，风格档案存入 `data/author-styles/`，下载和后台任务文件位于 `data/` 与 `cache/`。这些目录与 `.env` 已加入 Git 忽略规则。

每位用户使用自己的配置和存储目录。工作目录可通过 `MEDIA_ANALYSIS_WORKSPACE` 指定。浏览器 Cookie 文件可放入 `data/download/cookies/`，按平台命名；其他可调项见 `.env.example`。

## 🧩 源码分工

```text
src/
├── mcp/              # 服务入口、工具注册与资源接口
│   └── tools/        # 按作者、媒体、风格与热点分组，说明各工具的入参和出参
├── services/         # 采集、转写和风格档案的业务操作
├── infrastructure/   # 平台请求、本地存储、后台任务和资源读取
├── schemas/          # 结构化数据模型
├── prompts/          # 宿主使用的提示词和方法参考
├── config.py         # 工作目录和环境变量
└── errors.py         # 业务错误
```

工具使用 `fastmcp.FastMCP` 的装饰器注册，通过 `Depends` 注入业务服务；类型注解自动生成接口 Schema。安装时将 `src/` 映射为 `media_analysis` 包，启动命令仍为 `python -m media_analysis`。
