# -*- coding: utf-8 -*-
"""
治理与体验路由：
- POST /api/sessions/demo              一键创建/打开免 Key 防诈演示会话
- POST /api/qc/check                   实时校验任意防诈文案/剧本合规与适老化
- GET  /api/project/{sid}/qc-report    获取会话六阶段合规与 VLM 质检报告
- POST /api/cost/estimate              生成前按模型/集数/分辨率预估费用
- GET  /api/project/{sid}/cost         核算会话当前累计 API 费用
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.dependencies import workflow_engine
from core.compliance import evaluate_script_compliance, evaluate_session_compliance
from core.cost_estimator import calculate_session_cost, estimate_project_cost
from core.demo_session import ensure_demo_session

router = APIRouter(tags=["Governance & Demo"])


class ComplianceCheckRequest(BaseModel):
    text: str


class CostEstimateRequest(BaseModel):
    episodes: Optional[int] = 2
    llm_model: Optional[str] = "qwen3.5-plus"
    vlm_model: Optional[str] = "qwen3.5-plus"
    image_t2i_model: Optional[str] = "doubao-seedream-5-0-260128"
    image_it2i_model: Optional[str] = "doubao-seedream-5-0-260128"
    video_model: Optional[str] = "wan2.7-i2v"
    video_first_frame_model: Optional[str] = None
    video_start_end_model: Optional[str] = None
    video_reference_model: Optional[str] = None
    video_generation_mode: Optional[str] = "first_frame"
    video_resolution: Optional[str] = "720P"
    budget_cny: Optional[float] = None


class DemoCreateRequest(BaseModel):
    force_rebuild: bool = False


@router.post("/api/sessions/demo")
async def create_or_open_demo_session(req: Optional[DemoCreateRequest] = None):
    force = bool(req.force_rebuild) if req else False
    return ensure_demo_session(workflow_engine, force_rebuild=force)


@router.post("/api/qc/check")
async def check_script_compliance(req: ComplianceCheckRequest):
    return evaluate_script_compliance(req.text)


@router.get("/api/project/{session_id}/qc-report")
async def get_project_qc_report(session_id: str):
    state = workflow_engine.get_state(session_id)
    if not state:
        raise HTTPException(404, "Session not found")
    return evaluate_session_compliance(state.artifacts or {}, state.meta or {})


@router.post("/api/cost/estimate")
async def estimate_cost(req: CostEstimateRequest):
    return estimate_project_cost(req.model_dump())


@router.get("/api/project/{session_id}/cost")
async def get_project_cost(session_id: str):
    state = workflow_engine.get_state(session_id)
    if not state:
        raise HTTPException(404, "Session not found")
    return calculate_session_cost(state.artifacts or {}, state.meta or {})
