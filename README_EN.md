<h1 align="center">Eryu (二瑜)</h1>

<p align="center">
  <b>An AIGC Video Production Pipeline for Elderly Anti-Fraud Awareness Films</b><br/>
  <sub>6-Stage Human-in-the-Loop Workflow · Anti-Fraud Compliance & VLM QC · Cost Estimator & Budget Guard · Elder-Friendly Delivery · Zero-Key Demo Mode</sub>
</p>

<p align="center">
  <a href="./README.md">简体中文</a> | <b>English</b> | <a href="./CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.3.0-0f766e.svg" alt="Version">
  <img src="https://img.shields.io/badge/Python-3.10+-3776ab.svg" alt="Python">
  <img src="https://img.shields.io/badge/Next.js-16-000000.svg" alt="Next.js">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ed.svg" alt="Docker Compose">
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License">
</p>

<p align="center">
  <img src="./docs/assets/home-demo.png" alt="Eryu Home: Zero-Key Demo Banner, Pre-flight Compliance Check, and 6-Stage Cost Estimator" width="100%">
</p>

---

## 🎯 Why Eryu?

Generic one-shot text-to-video tools and entertainment short-drama studios fail in financial and community anti-fraud campaigns for four reasons: **leaking real institution names, depicting actionable scam steps, producing fast speech/tiny captions hard for seniors to follow, and burning video API budgets blindly**.

**Eryu** is a vertical B2B **AIGC production workbench & Agent Harness** tailored for elderly anti-fraud public-service films. Start from an anti-fraud theme, campaign outline, or checklist of reminders for seniors, and Eryu runs a **6-stage dedicated-agent pipeline** that produces **reviewable, editable, locally regeneratable, and auditable** assets all the way to elder-friendly video and subtitle delivery.

> **Built-in Domain Compliance & Accessibility Guardrails**
> - **Institution Anonymization**: Automatically blocks real commercial bank names and standardizes client references to 「某银行」 ("A Bank").
> - **Anti-Instructional Scam Guard**: Focuses on scam recognition and pause-to-verify habits; refuses actionable criminal/phishing procedures.
> - **Elder-Friendly Output**: Short plain-language sentences, clear verification reminders, `0.85x` slow narration, high-contrast large captions, and `.srt` subtitle export.

---

## 🖼️ Live Interface Walkthrough

### 1. Home Workbench: Zero-Key Demo, Compliance Pre-Flight & Cost Estimator

Try the full 6-stage pipeline at ¥0 cost with zero API keys via the **Zero-Key Demo** banner. Before launching paid generations, run an instant compliance pre-flight check and review a live 6-stage CNY cost breakdown with a configurable budget threshold warning.

![Home Workbench: Zero-Key Demo, Compliance Pre-Flight, and Cost Estimator](./docs/assets/home-demo.png)

### 2. Governance Drawer: Compliance Guardrails, VLM Asset QC & Cost Ledger

Open the **Governance Center** drawer from the top bar at any stage to inspect the overall QC score, compliance rule checks, elder readability diagnostics, visual asset coverage, storyboard continuity checks, and per-stage billed API costs across regenerated versions.

![Governance Drawer: Character Assets and Compliance & VLM QC Report](./docs/assets/governance-qc.png)

### 3. Stage 6 Elder-Friendly Post-Production: Video & `.srt` Delivery

Post-production concatenates approved clips, generates elder-friendly `.srt` timelines, and supports `0.85x` slow TTS narration plus high-contrast large caption burn-in (with graceful offline fallback), delivering both final MP4 playback and `.srt` download.

![Stage 6 Post-Production: Final Video Preview and Subtitle Export](./docs/assets/post-production.png)

---

## ✨ Key Capabilities

| Capability | Highlights | Problem Solved |
| :--- | :--- | :--- |
| 🛡️ **Compliance & VLM QC Engine** | Pre-flight prompt check + 6-dimension session audit (institution anonymization, anti-scam-instruction guard, elder readability, asset/storyboard/reference coverage) | Prevents compliance violations and makes quality review transparent and repeatable |
| 💰 **Cost Estimator & Budget Guard** | Reference pricing across major LLM/VLM/image/video models with resolution & mode multipliers, budget alerts, and version-aware billing ledger | Eliminates blind video-API overspending; encourages validating first frames before batch video generation |
| 🆓 **Zero-Key Demo Mode** | Built-in local Pillow + FFmpeg synthetic 6-stage demo project (`demo_anti_fraud_001`) with character/scene cards, storyboard, reference frames, playable MP4, and `.srt` | Enables instant zero-cost evaluation without configuring any third-party credentials |
| 🎬 **6-Stage HITL Control** | Planning → Character/Scene → Storyboard → First-Frame Refs → Video Clips → Post-Production; edit any item and regenerate locally while preserving version history | Avoids re-running the entire pipeline for single-shot fixes; maintains character consistency |
| 👵 **Elder-Friendly Post-Production** | Toggleable `0.85x` slow narration, high-contrast large captions, and downloadable `.srt` subtitles | Tailored for bank branch displays, community halls, and senior mobile viewing |
| 🧩 **Pluggable Providers & Multi-Surface** | DashScope (Qwen/Wan), Volcengine ARK (Seedream/Seedance), Kling, OpenAI, Gemini, DeepSeek; available as WebUI and Agent Skill (`SKILL.md`) | Avoids vendor lock-in and integrates into coding/chat agent workflows |

### 🎥 Three Video Generation Modes

- **First-frame to video (`first_frame`, recommended)**: Starts from Stage 4 approved first-frame references for best visual stability and cost efficiency.
- **First-and-last-frame to video (`start_end`)**: Uses current and next shot references as start/end anchors for smoother shot transitions.
- **Reference-to-video (`reference`)**: Feeds character and scene portraits directly as visual anchors for identity consistency.

---

## 🏗️ Architecture

<p align="center">
  <img src="./docs/assets/architecture.svg" alt="Eryu 3-Layer System Architecture" width="100%">
</p>

- **Layer 1 · 6-Stage Orchestrator State Machine (`eryu/eryu/backend/core/orchestrator.py` + `agents/`)**: Coordinates six specialized agents, persists atomic JSON session snapshots, and streams progress via SSE.
- **Layer 2 · Agent Harness Governance Layer (`backend/core/compliance.py`, `cost_estimator.py`, `demo_session.py`)**:
  - `POST /api/sessions/demo` — Create/load the zero-cost 6-stage anti-fraud demo session
  - `POST /api/qc/check` — Run pre-flight compliance & elder-readability checks
  - `GET /api/project/{session_id}/qc-report` — Retrieve full session compliance & VLM QC report
  - `POST /api/cost/estimate` — Estimate 6-stage CNY spend before generation
  - `GET /api/project/{session_id}/cost` — Calculate actual session spend from persisted asset versions
- **Layer 3 · Entry Surfaces & Pluggable Models**: Next.js 16 + React 19 web workbench (`eryu/eryu/frontend`), lightweight short-form pipelines (photo-story / motion transfer / digital human), and an Agent Skill package (`SKILL.md`).

---

## 🚀 Quick Start

### Option 1: Docker Compose (Fastest — Works Without API Keys)

```bash
git clone https://github.com/angezhng-arch/eryu-aigc.git
cd eryu-aigc/eryu/eryu
docker compose up --build
```

Open **http://localhost:3000** and click **「免 Key 体验 Demo」** to explore the full 6-stage anti-fraud demo immediately. Add API keys later in the web **Settings** page or `backend/config.yaml`.

### Option 2: One-Click Local Installer

Requires **Python 3.10+** (3.12 recommended), **Node.js 18+** / **npm 9+**, **ffmpeg**, and optionally [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/angezhng-arch/eryu-aigc.git
cd eryu-aigc/eryu/eryu
chmod +x install.sh
./install.sh
```

> Skip frontend production build: `ERYU_SKIP_FRONTEND_BUILD=1 ./install.sh`

### Option 3: Development Mode & Unit Tests

```bash
# 1. Start backend (http://127.0.0.1:8000)
cd eryu/eryu/backend
uv sync --python 3.12
cp config.yaml.example config.yaml
uv run python api_server.py

# 2. Start frontend in a new terminal (http://127.0.0.1:3000)
cd eryu/eryu/frontend
npm ci
npm run dev

# 3. Run backend governance & demo unit tests
cd eryu/eryu/backend
.venv/bin/python -m unittest discover -s tests -v
```

---

## 🔧 Configuration (BYOK)

Backend settings live in `eryu/eryu/backend/config.yaml` (git-ignored) and can also be edited from the web **Settings** page.

| Provider | Config Field | Typical Usage |
| :--- | :--- | :--- |
| **DashScope** | `dashscope.api_key` | Qwen LLM/VLM, Wan image/video |
| **Volcengine ARK** | `ark.api_key` | Doubao Seedream images, Seedance video |
| **Kling** | `kling.access_key` / `secret_key` | Kling video generation |
| **OpenAI** | `openai.api_key` | GPT text/vision, OpenAI images |
| **Gemini** | `gemini.api_key` | Gemini text/vision |
| **DeepSeek** | `deepseek.api_key` | DeepSeek text |

Only configure keys for the providers you actually use. Zero-Key Demo Mode, Compliance Pre-Flight, and Cost Estimation work out of the box without any keys. See `eryu/eryu/backend/models/config_model.py` for the full supported model catalog.

---

## 📁 Repository Layout

```text
eryu-aigc/
├── README.md / README_EN.md        # Bilingual product documentation
├── CHANGELOG.md                    # Release history (v1.0.0 → v1.3.0)
├── docs/assets/                    # Architecture SVG and live UI screenshots
├── SKILL.md & references/          # Agent Skill definition
└── eryu/eryu/
    ├── docker-compose.yml          # One-command containerized deployment
    ├── install.sh                  # Local bootstrap script
    ├── backend/                    # FastAPI server, 6-stage agents, compliance/cost/demo engines & tests
    │   └── code/                   # Local runtime artifacts (git-ignored)
    └── frontend/                   # Next.js 16 + React 19 workbench & Governance Drawer
```

---

## 🗺️ Release History & Roadmap

See [CHANGELOG.md](./CHANGELOG.md) for full details:

- [x] **v1.0.0**: 6-stage elderly anti-fraud video production workflow (FastAPI + Next.js + Agent Skill)
- [x] **v1.1.0**: Anti-fraud compliance & elder readability QC engine, multi-model cost estimator, zero-key demo mode, elder-friendly `0.85x` subtitle post-production, and Docker Compose
- [x] **v1.2.0**: WebUI Zero-Key Demo banner, pre-flight compliance check, live cost breakdown card, Governance Drawer, and `.srt` download
- [x] **v1.3.0**: Bilingual product README, live UI screenshots, 3-layer architecture diagram, and `CHANGELOG.md`
- [ ] **Upcoming**:
  - [ ] Multi-agent cross-review loops (screenwriter / director / compliance reviewer with automatic revision)
  - [ ] Automated frame-level cross-shot VLM identity & wardrobe drift scoring
  - [ ] High-frequency anti-fraud scenario templates & regional slow-speech dialect narration packs

---

## 📄 License

[MIT](./LICENSE) © 2026 Eryu
