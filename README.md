<h1 align="center">二瑜 Eryu</h1>

<p align="center">
  <b>面向金融与社区场景的老年人防诈骗宣传片 AIGC 生产流水线</b><br/>
  <sub>六阶段人工介入可控生产 · 防诈合规红线与 VLM 质检 · 成本估算与预算护栏 · 适老化慢语速大字幕交付 · 免 API Key 演示模式</sub>
</p>

<p align="center">
  <b>简体中文</b> | <a href="./README_EN.md">English</a> | <a href="./CHANGELOG.md">更新日志</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.3.0-0f766e.svg" alt="Version">
  <img src="https://img.shields.io/badge/Python-3.10+-3776ab.svg" alt="Python">
  <img src="https://img.shields.io/badge/Next.js-16-000000.svg" alt="Next.js">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ed.svg" alt="Docker Compose">
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License">
</p>

<p align="center">
  <img src="./docs/assets/home-demo.png" alt="二瑜 Eryu 首页：免 Key 演示入口、防诈合规预检与生成前 6 阶段成本估算" width="100%">
</p>

---

## 🎯 为什么做二瑜（Eryu）？

通用「一句话文生视频」或娱乐向 AI 短剧工具，在金融网点与社区公益反诈场景下往往面临四个硬伤：**真实机构名误露出、作案细节过度还原、老年观众听不清看不清、盲跑视频接口导致预算失控**。

**二瑜（Eryu）** 定位为垂直 B 端反诈公益宣传片的 **AIGC 生产工作台与 Agent Harness**。只需输入一句防诈主题、一份宣传提纲或几条给老年观众的提示要点，系统就会通过 **6 个专职 Agent 阶段** 产出**可审查、可修改、可局部重生成、可量化质检**的中间资产，最终交付适配老年人群体的防诈骗宣传成片与字幕文件。

> **行业合规与适老化默认约束**
> - **委托方统一脱敏**：如涉及委托金融机构，一律使用「某银行」，自动拦截真实商业机构名称。
> - **反教唆红线**：聚焦常见骗术识别与停下来核实，拒绝输出可复用的作案技术细节或违法操作步骤。
> - **适老化表达与交付**：通俗短句、明确行动提醒（如挂断、联系亲友、到某银行网点当面核实），支持 `0.85x` 慢语速旁白、高对比度大字号字幕与 `.srt` 双交付。

---

## 🖼️ 真实运行界面一览

### 1. 首页工作台：免 Key 演示 + 合规预检 + 生成前成本估算

访客无需配置任何模型 API Key，点击「免 Key 体验 Demo」即可零花费进入完整 6 阶段防诈项目；正式创作前，可一键进行防诈合规预检，并按集数、分辨率与视频生成模式实时拆分 6 阶段预估花费，超出预算上限自动提醒。

![首页工作台：免 Key 演示、合规预检与费用估算](./docs/assets/home-demo.png)

### 2. 治理中心：防诈合规红线、适老化体检与 VLM 质检报告

生产过程中可随时从顶部导航栏打开「治理中心」抽屉，查看综合审查结论与分项打分（委托方机构脱敏、反教唆拦截、老年受众句长与行动提醒、角色/场景定妆资产覆盖率、分镜站位连续性、首帧参考图质量），并一键切换至「成本核算」查看按历史生成版本统计的实际累计开销。

![治理中心：角色资产管理与合规 VLM 质检报告](./docs/assets/governance-qc.png)

### 3. 阶段 6 适老化后期交付：成片预览与 `.srt` 字幕导出

后期剪辑阶段自动完成视频片段拼接、适老化时间轴字幕生成（支持 `0.85x` 慢语速旁白与高对比度大字号字幕烧录，离线环境自动降级保障成片可用），支持在线播放预览及 MP4 + `.srt` 双文件下载。

![阶段 6 适老化后期交付：成片预览与字幕下载](./docs/assets/post-production.png)

---

## ✨ 核心能力矩阵

| 能力维度 | 核心特性 | 解决的业务痛点 |
| :--- | :--- | :--- |
| 🛡️ **防诈合规与 VLM 质检引擎** | 生成前一键预检 + 全流程 6 项审查评分（脱敏拦截、反教唆拦截、适老化句长与行动提醒、角色/场景/首帧/站位闭环校验） | 杜绝宣传片出现真实机构名或可复用诈骗细节，让内容审核有据可依 |
| 💰 **成本估算与预算上限保护** | 覆盖主流 LLM / VLM / 图像 / 视频模型参考单价与分辨率系数，生成前拆解 6 阶段预估花费、生成后按实际版本数核算账单 | 解决视频大模型调用昂贵、盲跑抽卡超支问题，默认提醒先确认首帧再生成视频 |
| 🆓 **免 API Key 演示模式** | 内置本地 Pillow + FFmpeg 原创合成的 6 阶段防诈演示包（`demo_anti_fraud_001`），含角色/场景图、分镜、参考图、可播 MP4 与 `.srt` | 评审与访客零配置即可体验完整产品交互与成片效果，无外部水印刷屏 |
| 🎬 **六阶段 HITL 可控生产** | 宣传策划 → 角色/场景 → 分镜规划 → 首帧参考图 → 视频片段 → 后期剪辑；每步可视化确认、支持单镜/单角色局部重生成与多版本保留 | 避免黑盒文生视频「改一处重跑全局」，稳定控制人物形象与跨镜连续性 |
| 👵 **适老化后期双交付** | 默认开启适老化后期（`0.85x` 慢语速旁白 + 高对比度大字号字幕），自动导出标准 `.srt` 字幕与最终成片 MP4 | 适配社区大屏、银行网点厅堂电视与老年群体手机观看习惯 |
| 🧩 **多供应商可插拔 + 多入口** | 支持 DashScope（通义/万相）、火山方舟（Seedream/Seedance）、可灵、OpenAI、Gemini、DeepSeek；同时提供 WebUI 与 Agent Skill（`SKILL.md`） | 不绑定单一厂商，支持 Web 协同生产及 Claude Code / Codex / IM 通道调用 |

### 🎥 三种视频生成方式

阶段 5 支持在「生成配置」中灵活切换并独立指定模型：
- **首帧生视频（`first_frame`，推荐）**：以阶段 4 审核通过的首帧参考图为起点，结合分镜动作提示生成片段，稳定性与性价比最高。
- **首尾帧生视频（`start_end`）**：以当前镜与下一镜参考图分别作为首尾帧，强化镜头间过渡衔接。
- **参考图生视频（`reference`）**：直接输入角色定妆图与场景底图作为视觉锚点，强调人物与空间一致性。

---

## 🏗️ 系统架构

<p align="center">
  <img src="./docs/assets/architecture.svg" alt="二瑜 Eryu 三层系统架构图" width="100%">
</p>

- **Layer 1 · 六阶段生产状态机（`eryu/eryu/backend/core/orchestrator.py` + `agents/`）**：由统一编排器驱动 `ScriptWriterAgent`、`CharacterDesignerAgent`、`StoryboardAgent`、`ReferenceGeneratorAgent`、`VideoDirectorAgent` 与 `VideoEditorAgent`，每次产出均原子落盘为 JSON 会话快照并通过 SSE 推送实时进度。
- **Layer 2 · Agent Harness 治理与交付保障层（`backend/core/compliance.py`、`cost_estimator.py`、`demo_session.py`）**：将防诈合规红线、适老化可读性评估、成本核算与免 Key 演示会话沉淀为独立 API：
  - `POST /api/sessions/demo` — 生成/打开零花费 6 阶段防诈演示会话
  - `POST /api/qc/check` — 生成前防诈合规与适老化快速预检
  - `GET /api/project/{session_id}/qc-report` — 获取项目完整合规与 VLM 质检报告
  - `POST /api/cost/estimate` — 生成前按集数/分辨率/模式拆分 6 阶段估算成本
  - `GET /api/project/{session_id}/cost` — 按实际历史版本数核算各阶段累计 API 费用
- **Layer 3 · 多入口与可插拔模型层**：包含 Next.js 16 + React 19 Web 工作台（`eryu/eryu/frontend`）、轻量短流程 Pipeline（防诈提示图文短视频 / 动作迁移 / 数字人口播），以及面向编码与聊天代理封装的 `SKILL.md`。

---

## 📋 典型防诈样例产出闭环（`demo_anti_fraud_001`）

以内置免 Key 演示项目 **《不点陌生链接，网点当面核实》** 为例，完整 6 阶段流转如下：

| 阶段 | 核心产出 | 质检与成本表现 |
| :--- | :--- | :--- |
| **01 宣传策划** | 围绕「账户异常」冒充客服骗局输出通俗短句剧本与行动提醒，委托方统一为「某银行」 | 脱敏检查通过 · 反教唆通过 · 平均句长 `25.6` 字 |
| **02 角色与场景** | 生成 2 名角色定妆资产（`陈阿姨` 68 岁退休教师、`小林` 某银行社区网点大堂经理）+ 2 个场景底图（社区家庭客厅、某银行网点大厅） | 资产覆盖率 `2/2 · 2/2`，支持手动替换或上传定妆照 |
| **03 分镜规划** | 拆分为 3 段 `5s` 镜头（陌生来电焦虑 → 挂断核实 → 网点当面确认），明确人物左右站位连续性 | 分镜字段与站位约束完整（`3/3`） |
| **04 首帧参考图** | 绑定角色与场景底图生成 3 张分镜首帧图，供人工确认后再进入视频算力阶段 | 首帧覆盖率 `3/3` |
| **05 视频片段** | 产出 3 段 `5s` H.264 视频片段，支持单镜重生成与历史版本切换 | 片段覆盖率 `3/3` |
| **06 适老化后期** | 拼接输出 `15s` 最终成片 MP4 + 标准 `.srt` 适老化字幕文件 | 综合质检 **100/100** · Demo 实付 `¥0.00`（真实模型参考价约 `¥7.51`） |

---

## 🚀 快速开始

### 方式一：Docker Compose 一键启动（最省心，免 Key 可直接体验）

```bash
git clone https://github.com/angezhng-arch/eryu-aigc.git
cd eryu-aigc/eryu/eryu
docker compose up --build
```

启动完成后访问 **http://localhost:3000**，点击首页顶部 **「免 Key 体验 Demo」** 即可零配置浏览完整 6 阶段防诈演示项目；如需调用真实大模型，可在前端「设置」页或 `backend/config.yaml` 中填入密钥。

### 方式二：本地一键脚本安装

前置依赖：**Python 3.10+**（推荐 3.12）、**Node.js 18+** / **npm 9+**、**ffmpeg**（推荐安装 [`uv`](https://docs.astral.sh/uv/)）。

```bash
git clone https://github.com/angezhng-arch/eryu-aigc.git
cd eryu-aigc/eryu/eryu
chmod +x install.sh
./install.sh
```

> 如需暂跳过前端生产构建：`ERYU_SKIP_FRONTEND_BUILD=1 ./install.sh`

### 方式三：开发模式启动与单元测试

```bash
# 1. 启动后端（http://127.0.0.1:8000）
cd eryu/eryu/backend
uv sync --python 3.12
cp config.yaml.example config.yaml
uv run python api_server.py

# 2. 新终端启动前端（http://127.0.0.1:3000）
cd eryu/eryu/frontend
npm ci
npm run dev

# 3. 运行后端治理与演示模式单元测试
cd eryu/eryu/backend
.venv/bin/python -m unittest discover -s tests -v
```

---

## 🔧 模型配置（BYOK 本地密钥）

配置文件位于 `eryu/eryu/backend/config.yaml`（已加入 `.gitignore`，切勿提交真实密钥），也可直接在 Web 前端「设置」页面可视化修改。

| 平台 | 配置字段 | 适用环节 |
| :--- | :--- | :--- |
| **DashScope（通义）** | `dashscope.api_key` | 通义千问 LLM/VLM、通义万相 Wan 图像/视频 |
| **火山方舟 ARK** | `ark.api_key` | 豆包 Seedream 图像、Seedance 视频 |
| **Kling（可灵）** | `kling.access_key` / `secret_key` | 可灵视频生成 |
| **OpenAI** | `openai.api_key` | GPT 文本/视觉、OpenAI 图像 |
| **Gemini** | `gemini.api_key` | Gemini 文本/视觉 |
| **DeepSeek** | `deepseek.api_key` | DeepSeek 文本 |

> 只需配置你实际选用模型对应的平台密钥；未配置任何密钥时，仍可完整使用「免 Key 演示模式」、防诈合规预检与成本估算功能。可用模型清单见 `eryu/eryu/backend/models/config_model.py`。

---

## 📁 仓库结构与产物留存

```text
eryu-aigc/
├── README.md / README_EN.md        # 中英双语产品文档
├── CHANGELOG.md                    # 版本迭代记录（v1.0.0 → v1.3.0）
├── docs/assets/                    # 原创架构图与真实本地运行截图
├── SKILL.md & references/          # 面向 Coding/IM Agent 的 Skill 封装
└── eryu/eryu/
    ├── docker-compose.yml          # 前后端一键容器编排
    ├── install.sh                  # 本地一键安装脚本
    ├── backend/                    # FastAPI 后端、6 阶段 Agents、合规/成本/Demo 引擎与单测
    │   └── code/                   # 本地运行时落盘目录（.gitignore 忽略）
    │       ├── data/sessions/      # 会话状态快照 (JSON)
    │       └── result/             # 角色图、参考图、视频片段、最终成片与 .srt 字幕
    └── frontend/                   # Next.js 16 + React 19 可视化工作台与治理抽屉
```

---

## 🗺️ 版本演进与路线图

完整迭代记录请参阅 [CHANGELOG.md](./CHANGELOG.md)：

- [x] **v1.0.0**：六阶段老年人防诈骗宣传片生产流水线（FastAPI + Next.js + Agent Skill）
- [x] **v1.1.0**：防诈合规红线与适老化 QC 引擎、多模型成本估算与核算、免 API Key 演示模式、适老化 `0.85x` 慢语速字幕后期与 Docker Compose
- [x] **v1.2.0**：Web 前端免 Key Demo 入口、生成前合规预检与实时费用卡、治理中心抽屉与 `.srt` 字幕下载
- [x] **v1.3.0**：产品级中英双语文档、真实界面截图、三层架构图与 `CHANGELOG.md`
- [ ] **下一阶段规划**：
  - [ ] 多 Agent 角色互评闭环（编剧 / 导演 / 合规审校独立记忆与自动打回重做）
  - [ ] 面向跨镜头的自动化视觉连贯性评分（VLM 帧级人物与服装漂移检测）
  - [ ] 高频骗术模板库（冒充客服、养老理财、保健品推销、冒充公检法、AI 换脸亲友求助）与方言慢语速配音包

---

## 📄 License

[MIT](./LICENSE) © 2026 二瑜 (Eryu)
