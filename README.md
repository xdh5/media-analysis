<div align="center">

# 🔎 Media Analysis

### 复盘抖音，发现热点，学习优秀作品。

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-容器部署-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![FastMCP](https://img.shields.io/badge/FastMCP-MCP_工具-7C3AED)](https://github.com/jlowin/fastmcp)

**[✨ 功能](#-功能) · [🚀 安装](#-安装) · [💬 使用](#-使用)**

</div>

---

看看自己的抖音做得怎么样，大家最近在聊什么，再找些好作品，学学别人怎么写。

## ✨ 功能

### 📊 抖音账号分析

| 工具 | 用来干什么 |
| --- | --- |
| 账号信息 | 看看账号现在有多少粉丝、关注了多少人、一共收到多少赞 |
| 粉丝变化 | 最近涨了多少粉、多少人取关？可以按天看，也可以选一段时间 |
| 每日趋势 | 看每天有多少播放和互动，比前一天涨了还是跌了 |
| 作品列表 | 翻翻自己发过的视频，公开、私密都能查，也能看到预约中的作品 |
| 作品表现 | 挑几条视频，看看播放量、点赞、完播率、大家看了多久、带来多少粉丝 |
| 作品细分 | 观众从哪儿点进来的？搜了什么词？大多是什么年龄、哪个地区的人？ |

### 🔥 四平台热点

看看 **抖音、快手、B站、知乎** 现在什么最热，带上排名、热度和链接，方便找选题。不用登录。

### 🎬 作品收集

| 工具 | 用来干什么 |
| --- | --- |
| 按作者采集 | 给一个作者主页，说要几条，把还没收集过的视频转成文字存下来 |
| 下载视频 | 把视频链接或分享文字贴过来，下载到电脑里 |
| 音视频转文字 | 把音频或视频里的话转成文字，改好错字后也能存回来 |

### ✍️ 作者风格

| 工具 | 用来干什么 |
| --- | --- |
| 准备风格分析 | 给一个作者主页和作品数量，把原文准备好，研究他怎么起标题、开头、讲内容、选标签 |
| 保存分析结果 | 把学到的写法存下来，以后写稿时拿来参考。可以存多位作者，也能更新之前的结果 |

## 🚀 安装

准备好 Docker，在 PowerShell 中执行：

```powershell
git clone https://github.com/xdh5/media-analysis.git
cd media-analysis
Copy-Item .env.example .env
docker build -t media-analysis .
```

打开 `.env`，按需要填写：

| 配置 | 用途 |
| --- | --- |
| `DY_COOKIES` | 抖音网页 Cookie，用于收集作者作品和下载视频 |
| `DY_CREATOR_COOKIES` | 抖音创作者中心 Cookie，用于查看自己的账号数据 |
| `GROQ_API_KEY` | Groq 密钥，用于音视频转文字 |
| `SPH_COOKIE` | 腾讯元宝 Cookie，用于视频号下载 |

在支持 MCP 的客户端中添加下面的启动命令，工作目录选仓库目录：

```powershell
docker run --rm -i --env-file .env -v "${PWD}/data:/app/data" -v "${PWD}/cache:/app/cache" media-analysis
```

## 💬 使用

> 看看我最近30天的播放量和涨粉变化。

> 查一下抖音、快手、B站和知乎今天的热点。

> 用这位作者主页里的20条作品分析他的写作风格，保存下来供以后参考。
