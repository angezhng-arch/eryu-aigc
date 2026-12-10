# Changelog

All notable changes to **二瑜 Eryu (`eryu-aigc`)** are documented in this file.

## [v1.3.0] - 2026-12-10

### Added
- **产品级中英双语 README**：新增真实本地运行界面截图（首页免 Key 演示与费用估算、合规与 VLM 质检报告抽屉、后期成片与字幕交付）、原创架构图 `docs/assets/architecture.svg`、防诈样例产出展示与常见排障指南。
- **`CHANGELOG.md`**：建立版本迭代记录，清晰呈现从初始工作流到治理与体验升级的演进路径。

## [v1.2.0] - 2026-12-10

### Added
- **首页免 Key 演示模式入口**：新增一键「免 Key 体验 Demo」横幅，访客无需填写任何 API Key 即可体验完整 6 阶段防诈骗宣传片工作流。
- **生成前实时费用估算与预算上限**：在首页输入栏下方实时展示按集数、分辨率、生成模式拆分的预估人民币花费与省钱提示，并支持自定义预算阈值预警。
- **生成前合规预检**：支持一键对输入防诈主题进行真实机构名脱敏、反教唆作案细节与适老化表达快速预检。
- **治理中心抽屉（`GovernanceDrawer`）**：在顶部导航栏新增「质检分数」与「费用核算」入口，直观展示防诈合规红线、适老化可读性、VLM 视觉资产覆盖率、分镜站位连续性检查及各阶段花费明细。
- **适老化后期开关与字幕下载**：支持在首页配置中开启/关闭「适老化后期（0.85x 慢语速旁白 + 大字号字幕）」，并在阶段 6 成片页支持下载 `.srt` 字幕文件。

## [v1.1.0] - 2026-12-10

### Added
- **防诈合规红线与适老化 QC 引擎（`backend/core/compliance.py`）**：新增机构脱敏拦截（禁止真实银行名称）、反教唆作案细节检查、适老化句长与行动提醒检测以及六阶段视觉连续性覆盖汇总，开放 `POST /api/qc/check` 与 `GET /api/project/{session_id}/qc-report`。
- **多模型成本估算与核算引擎（`backend/core/cost_estimator.py`）**：覆盖主流 LLM / VLM / 图像 / 视频模型参考单价与分辨率/模式系数，开放 `POST /api/cost/estimate` 与 `GET /api/project/{session_id}/cost`。
- **免 API Key 演示会话生成器（`backend/core/demo_session.py`）**：基于本地 Pillow + FFmpeg 原创合成完整的 6 阶段防诈骗宣传片演示会话（含角色/场景图、分镜、参考图、可播放 MP4 片段、成片与 `.srt` 字幕），开放 `POST /api/sessions/demo`。
- **适老化后期合成增强（`backend/core/agents/editor_agent.py`）**：支持自动生成适老化 `.srt` 字幕、慢语速 Edge-TTS 旁白及大字号高对比度字幕烧录（离线环境自动优雅降级）。
- **Docker Compose 一键部署**：新增前后端 `Dockerfile` 与 `eryu/eryu/docker-compose.yml`，支持 `BACKEND_INTERNAL_URL` 容器内网代理。
- **自动化单元测试**：新增 `backend/tests/test_governance_and_demo.py`，覆盖合规红线拦截、适老化检测、成本估算与演示会话零扣费逻辑。

## [v1.0.0] - 2026-12-03

### Added
- 初始版本：二瑜（Eryu）六阶段老年人防诈骗宣传片 AIGC 生产流水线（宣传策划 → 角色/场景设计 → 分镜规划 → 首帧参考图 → 视频生成 → 后期剪辑）、FastAPI 后端、Next.js 前端与 Agent Skill 封装。
