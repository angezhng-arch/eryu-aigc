<h1 align="center">二瑜 Eryu</h1>

<p align="center">
  <b>服务于某银行的老年人防诈骗宣传片生产流程</b>
</p>

<p align="center">
  <b>简体中文</b> | <a href="./README_EN.md">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-purple.svg" alt="Python">
  <img src="https://img.shields.io/badge/Node.js-18+-green.svg" alt="Node">
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License">
  <img src="https://img.shields.io/badge/by-%E6%9F%90%E5%AE%9E%E9%AA%8C%E5%AE%A4-ff4444.svg" alt="某实验室">
</p>

---

## 📖 项目介绍

**二瑜（Eryu）** 是一套服务于某银行「老年人防诈骗」项目的宣传片视频生产流程。根据一句防诈主题、一份宣传提纲，或几条给老年观众的提示要点，系统会把它拆解成可执行的宣传片生产流水线，持续产出**可查看、可确认、可修改、可继续生成**的中间资产，最终交付面向老年观众的防诈骗宣传片。

它不是单点式的"文生视频"黑盒，而是一条专门制作防诈骗宣传片的生产线：

```
宣传策划 → 角色/场景设计 → 分镜规划 → 参考图生成 → 视频生成 → 后期剪辑
```

每一个阶段都由一个专职 Agent 负责，前一阶段的产物决定后一阶段的输入；所有关键节点都可视化、可编辑、可在修改后继续生成——更像一个**可协作的宣传片制作团队**，而不是一次性出片的工具。

宣传片需面向老年观众、用语通俗清楚；内容应帮助识别常见骗术并提醒停下来核实，不宜展示过细的作案步骤。如需提及委托方，一律使用「某银行」，不要使用真实机构名称。

---

## ✨ 核心特性

| 能力 | 说明 |
| --- | --- |
| 🎬 **从防诈主题到宣传成片** | 一条链路打通宣传策划、角色、分镜、参考图、视频片段与后期剪辑，把防诈骗宣传要点做成完整的宣传片工作流。 |
| 🖼️ **分镜驱动的可控创作** | 通过结构化宣传剧本、分镜规划与参考图生成，让人物一致性、镜头表达与画面风格更稳定、更可控，便于对老年观众讲清楚提示。 |
| ✍️ **可修改、可续写、可继续生成** | 支持宣传情节 / 分镜智能续写，也支持在角色、参考图、视频阶段修改后重新生成，避免每次都从头开始。 |
| 🧩 **多模型可插拔** | LLM / VLM / 图像 / 视频各环节均可在多家服务商间切换（通义、火山方舟、可灵、OpenAI、Gemini、DeepSeek 等）。 |
| 📲 **本地部署、产物留存** | 后端 + Web 前端本地运行，对宣传剧本、图片、视频片段与最终成片做全链路留存。 |

### 🎥 三种视频生成方式

主流程的视频生成阶段支持三种方式，可在生成配置中切换并分别配置模型：

- **首帧生视频**（推荐，最稳定）：以第四阶段生成的首帧参考图为起点，结合分镜提示词生成单个片段。
- **首尾帧生视频**：以当前片段参考图为首帧、下一片段参考图为尾帧，画面衔接更强。
- **参考图生视频**：直接读取角色图与场景图作为参考素材，强调角色 / 场景一致性。

---

## 🏗️ 架构

二瑜采用 **单编排器 + 多阶段 Agent** 的结构：一个 orchestrator 驱动状态机，按 6 个阶段依次调度专职 Agent，每个 Agent 完成后落盘产物并等待用户确认。

```
┌─────────────┐     ┌──────────────────────────────────────────────┐
│  Web 前端    │────▶│  Orchestrator（6 阶段状态机 / 会话持久化）        │
│ (Next.js)   │◀────│   ├─ ScriptWriterAgent     宣传策划             │
└─────────────┘     │   ├─ CharacterDesignerAgent 角色/场景设计        │
                    │   ├─ StoryboardAgent        分镜规划             │
┌─────────────┐     │   ├─ ReferenceGeneratorAgent 参考图生成          │
│  模型服务层   │◀────│   ├─ VideoDirectorAgent      视频生成            │
│ LLM/VLM/图/视│     │   └─ VideoEditorAgent        后期剪辑            │
└─────────────┘     └──────────────────────────────────────────────┘
```

- **后端**：Python + FastAPI，`orchestrator.py` 管理 6 阶段状态机与会话状态，各 `*_agent.py` 实现单阶段逻辑，`models/` 下封装各家 LLM / VLM / 图像 / 视频客户端。
- **前端**：Next.js + React，提供宣传片工作台、阶段确认、参数配置与产物预览。
- 后端默认 `http://localhost:8000`，前端默认 `http://localhost:3000`。

---

## 🚀 快速开始

### 环境要求

- **Python 3.10+**（推荐 3.12；注意：部分代码使用 3.10+ 语法，3.9 无法运行）
- **Node.js 18+** / **npm 9+**
- **ffmpeg**（视频拼接与音视频后处理需要）
- 推荐使用 [`uv`](https://docs.astral.sh/uv/) 管理后端环境

### 方式一：一键安装（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/example/eryu.git
cd eryu

# 2. 进入应用目录执行安装脚本
cd eryu/eryu
chmod +x install.sh
./install.sh
```

安装脚本会检查 Python / Node.js / npm / ffmpeg，安装前后端依赖，并把 `backend/config.yaml.example` 复制为 `backend/config.yaml`。

只想装依赖、暂时跳过前端构建：

```bash
ERYU_SKIP_FRONTEND_BUILD=1 ./install.sh
```

### 方式二：手动安装

```bash
# 后端
cd eryu/eryu/backend
uv sync --python 3.12          # 没有 uv 时可用 python -m venv venv && pip install -r requirements.txt
cp config.yaml.example config.yaml   # 然后填入 API Key、确认默认模型

# 前端（新终端）
cd eryu/eryu/frontend
npm install
```

### 启动

```bash
# 后端
cd eryu/eryu/backend
uv run python api_server.py            # http://localhost:8000

# 前端（新终端）
cd eryu/eryu/frontend
npm run dev                            # 开发模式；或 npm run build && npm start
```

打开 **http://localhost:3000**，在输入框写下防诈骗宣传主题即可开始制作。也可在前端「设置」页面填写 API Key 与默认模型，无需手改 YAML。

---

## 🔧 配置说明

后端配置统一保存在 `eryu/eryu/backend/config.yaml`（小写、层级化 YAML）。可直接编辑，也可在前端「设置」页面修改。

- `api_providers`：各模型服务平台的密钥、接口地址与代理开关。
- `models`：主流程使用的默认模型；缺少模型参数后端会直接报错，不做隐式兜底。
- `generation`：默认风格、长宽比、分辨率与视频生成方式。

> ⚠️ `config.yaml` 已加入 `.gitignore`，请把真实密钥填在这里，不要提交。

```yaml
project_name: Eryu

server:
  host: 127.0.0.1
  port: 8000

api_providers:
  openai:    { api_key: '', base_url: https://api.openai.com/v1 }
  gemini:    { api_key: '', base_url: https://generativelanguage.googleapis.com/v1beta }
  deepseek:  { api_key: '', base_url: https://api.deepseek.com/v1 }
  dashscope: { api_key: '', base_url: https://dashscope.aliyuncs.com/api/v1 }
  ark:       { api_key: '', base_url: https://ark.cn-beijing.volces.com/api/v3 }
  kling:     { access_key: '', secret_key: '', base_url: https://api-beijing.klingai.com }

models:
  llm: qwen3.5-plus
  vlm: qwen3.5-plus
  image_t2i: doubao-seedream-5-0-260128
  image_it2i: doubao-seedream-5-0-260128
  video_first_frame: wan2.7-i2v
  video_start_end: wan2.7-i2v
  video_reference: wan2.7-r2v

generation:
  style: realistic
  video_ratio: '16:9'
  video_resolution: 720P
  video_generation_mode: first_frame
```

### 密钥与平台对应关系

| 平台 | 配置字段 | 常用用途 |
| :--- | :--- | :--- |
| **DashScope（通义）** | `dashscope.api_key` | 通义千问、通义万相 Wan 图像/视频 |
| **火山方舟 ARK** | `ark.api_key` | 豆包 Seedream 图像、Seedance 视频 |
| **Kling（可灵）** | `kling.access_key` / `secret_key` | 可灵视频生成 |
| **OpenAI** | `openai.api_key` | GPT 文本/视觉、OpenAI 图像 |
| **Gemini** | `gemini.api_key` | Gemini 文本/视觉 |
| **DeepSeek** | `deepseek.api_key` | DeepSeek 文本 |

只需填写你实际选用模型所对应的平台密钥。例如默认图像模型是 `doubao-seedream-*` 则需配置 `ark.api_key`；默认视频模型是 `wan*` 则需配置 `dashscope.api_key`。可用模型清单以 `backend/models/config_model.py` 为准。

---

## 📁 产物说明

所有任务元数据与生成产物保存在 `eryu/eryu/backend/code/`：

```text
backend/code/
├── data/sessions/        # 会话元数据 (JSON)
└── result/
    ├── image/<session>/  # 角色/场景素材 + 分镜参考图
    ├── video/<session>/  # 生成的视频片段
    └── script/           # 剧本/分镜数据
```

- **Session ID**：毫秒级时间戳（如 `1778810088325`），关联主流程上下文与产物。

---

## 🗺️ 路线图

二瑜正在向**真·多 Agent 协作**方向演进：

- [ ] 角色级 Agent 互评（编剧 / 导演 / 连贯性审查各自带 loop 与记忆，互相 review）
- [ ] 独立的跨镜头连贯性 Agent（人物 / 场景一致性审查，可打回重做）
- [ ] 并发分镜 Agent + 汇总（多镜头并行生成）

---

## 🙏 致谢

本仓库曾附带一份独立归档的上游研究项目，分享版已省略。

## 📄 License

[MIT](./LICENSE) © 2026 某实验室
