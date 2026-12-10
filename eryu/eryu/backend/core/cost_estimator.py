# -*- coding: utf-8 -*-
"""
多模型视频生产成本估算与预算提醒模块。

基于公开 API 参考单价（人民币 CNY 估算），在生成前按六阶段拆分预估费用，
并在已有会话中根据真实生成的角色/场景/参考图/视频片段数量计算累计成本，
帮助 B 端交付团队避免视频模型“盲目抽卡”导致预算失控。
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

# 参考单价表（人民币 CNY，按公开 API 常见档位估算，实际费用以各服务商账单为准）
LLM_STAGE_UNIT_CNY: Dict[str, float] = {
    "qwen3.5-plus": 0.08,
    "qwen3.6-plus": 0.08,
    "qwen3.6-max-preview": 0.18,
    "deepseek-v3.2": 0.04,
    "deepseek-chat": 0.04,
    "gpt-4o": 0.35,
    "gpt-4.1": 0.30,
    "gemini-2.5-pro": 0.25,
    "gemini-2.5-flash": 0.06,
}

VLM_EVAL_UNIT_CNY: Dict[str, float] = {
    "qwen3.5-plus": 0.03,
    "qwen3.6-plus": 0.03,
    "gpt-4o": 0.12,
    "gemini-2.5-pro": 0.08,
    "gemini-2.5-flash": 0.02,
}

IMAGE_UNIT_CNY: Dict[str, float] = {
    "doubao-seedream-5-0-260128": 0.22,
    "doubao-seedream-4-0-250828": 0.20,
    "wan2.7-image": 0.20,
    "wan2.6-image": 0.18,
    "gpt-image-1": 0.55,
    "gemini-2.5-flash-image": 0.28,
}

# 视频模型按“单个 5 秒 720P 片段”的参考单价（CNY）
VIDEO_CLIP_UNIT_CNY: Dict[str, float] = {
    "wan2.7-i2v": 1.80,
    "wan2.7-r2v": 2.20,
    "wan2.6-i2v-flash": 1.10,
    "wan2.6-i2v": 1.60,
    "doubao-seedance-2-0-260128": 2.40,
    "doubao-seedance-1-5-pro": 2.00,
    "kling-v3": 3.20,
    "kling-v2-6": 2.50,
    "jimeng_ti2v_v30_pro": 2.10,
}

RESOLUTION_MULTIPLIER: Dict[str, float] = {
    "480P": 0.75,
    "720P": 1.0,
    "1080P": 1.5,
}

MODE_MULTIPLIER: Dict[str, float] = {
    "first_frame": 1.0,
    "start_end_frame": 1.15,
    "reference": 1.25,
}


def _lookup_price(table: Dict[str, float], model_name: Optional[str], default: float) -> float:
    if not model_name:
        return default
    name = str(model_name).strip()
    if name in table:
        return table[name]
    lower = name.lower()
    for k, v in table.items():
        if k.lower() in lower or lower in k.lower():
            return v
    return default


def estimate_project_cost(params: Dict[str, Any]) -> Dict[str, Any]:
    """在启动项目前，按集数、模型和分辨率预估六阶段总成本。"""
    episodes = max(1, min(20, int(params.get("episodes") or 2)))
    llm_model = str(params.get("llm_model") or "qwen3.5-plus")
    vlm_model = str(params.get("vlm_model") or "qwen3.5-plus")
    image_t2i = str(params.get("image_t2i_model") or "doubao-seedream-5-0-260128")
    image_it2i = str(params.get("image_it2i_model") or image_t2i)
    video_mode = str(params.get("video_generation_mode") or "first_frame")
    video_resolution = str(params.get("video_resolution") or "720P").upper()
    budget_limit = params.get("budget_cny")
    budget_cny = float(budget_limit) if budget_limit not in (None, "") else None

    if video_mode == "start_end_frame":
        video_model = str(params.get("video_start_end_model") or params.get("video_model") or "wan2.7-i2v")
    elif video_mode == "reference":
        video_model = str(params.get("video_reference_model") or params.get("video_model") or "wan2.7-r2v")
    else:
        video_model = str(params.get("video_first_frame_model") or params.get("video_model") or "wan2.7-i2v")

    # 经验估算：每集约 2 角色 + 1.5 场景（多集复用），每集约 4 个分镜视频片段
    est_assets = min(14, 3 + episodes * 2)
    est_segments = episodes * 4

    llm_unit = _lookup_price(LLM_STAGE_UNIT_CNY, llm_model, 0.10)
    vlm_unit = _lookup_price(VLM_EVAL_UNIT_CNY, vlm_model, 0.03)
    t2i_unit = _lookup_price(IMAGE_UNIT_CNY, image_t2i, 0.22)
    it2i_unit = _lookup_price(IMAGE_UNIT_CNY, image_it2i, 0.22)
    vid_unit = _lookup_price(VIDEO_CLIP_UNIT_CNY, video_model, 1.80)

    res_mul = RESOLUTION_MULTIPLIER.get(video_resolution, 1.0)
    mode_mul = MODE_MULTIPLIER.get(video_mode, 1.0)
    effective_vid_unit = round(vid_unit * res_mul * mode_mul, 2)

    stages: List[Dict[str, Any]] = [
        {
            "stage": "script_generation",
            "label": "1. 宣传策划与剧本",
            "model": llm_model,
            "units": f"{episodes} 集剧本 + 合规/台词复审",
            "cost_cny": round(llm_unit * (episodes * 2.5), 2),
        },
        {
            "stage": "character_design",
            "label": "2. 角色与场景设计",
            "model": f"{image_t2i} + {vlm_model}",
            "units": f"约 {est_assets} 组资产图（含 VLM 选优）",
            "cost_cny": round(est_assets * (t2i_unit * 1.5 + vlm_unit), 2),
        },
        {
            "stage": "storyboard",
            "label": "3. 分镜与站位连续性",
            "model": llm_model,
            "units": f"约 {est_segments} 个镜头片段 + 站位检查",
            "cost_cny": round(llm_unit * (episodes * 2.0), 2),
        },
        {
            "stage": "reference_generation",
            "label": "4. 首帧参考图生成",
            "model": f"{image_it2i} + {vlm_model}",
            "units": f"约 {est_segments} 张首帧参考图",
            "cost_cny": round(est_segments * (it2i_unit * 1.2 + vlm_unit), 2),
        },
        {
            "stage": "video_generation",
            "label": "5. 视频片段生成",
            "model": video_model,
            "units": f"约 {est_segments} 段（{video_resolution} / {video_mode}）",
            "cost_cny": round(est_segments * effective_vid_unit, 2),
        },
        {
            "stage": "post_production",
            "label": "6. 后期拼接与适老化配音字幕",
            "model": "本地 FFmpeg + Edge-TTS",
            "units": f"{episodes} 集成片（本地零 API 费用）",
            "cost_cny": 0.0,
        },
    ]

    total = round(sum(s["cost_cny"] for s in stages), 2)
    video_ratio = round((stages[4]["cost_cny"] / total) * 100, 1) if total > 0 else 0.0
    over_budget = budget_cny is not None and total > budget_cny

    tips: List[str] = []
    if video_ratio >= 65:
        tips.append(f"视频生成约占总成本 {video_ratio}%，建议在阶段 4 确认所有首帧参考图无误后再批量生成视频。")
    if video_resolution == "1080P":
        tips.append("当前为 1080P（成本约为 720P 的 1.5 倍），试拍/评审阶段可先用 720P 降低试错成本。")
    if over_budget and budget_cny is not None:
        tips.append(f"预估总成本 ¥{total:.2f} 已超过设定预算 ¥{budget_cny:.2f}，建议减少集数或切换更轻量的视频模型。")

    return {
        "currency": "CNY",
        "total_estimated_cny": total,
        "budget_cny": budget_cny,
        "over_budget": over_budget,
        "episodes": episodes,
        "video_resolution": video_resolution,
        "video_generation_mode": video_mode,
        "stages": stages,
        "tips": tips,
        "note": "费用按各模型公开 API 档位估算，实际账单以所配置服务商为准；演示模式不产生任何 API 费用。",
    }


def calculate_session_cost(
    artifacts: Dict[str, Any],
    meta: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """根据已有会话中实际产出的版本数（含重试/局部重生成）核算各阶段费用。"""
    meta = meta or {}
    is_demo = bool(meta.get("is_demo"))

    llm_model = str(meta.get("llm_model") or "qwen3.5-plus")
    vlm_model = str(meta.get("vlm_model") or "qwen3.5-plus")
    image_t2i = str(meta.get("image_t2i_model") or "doubao-seedream-5-0-260128")
    image_it2i = str(meta.get("image_it2i_model") or image_t2i)
    video_mode = str(meta.get("video_generation_mode") or "first_frame")
    video_resolution = str(meta.get("video_resolution") or "720P").upper()
    video_model = str(
        meta.get("video_first_frame_model")
        or meta.get("video_model")
        or "wan2.7-i2v"
    )

    script_eps = len((artifacts.get("script_generation") or {}).get("episodes") or [])
    char_art = artifacts.get("character_design") or {}
    char_versions = sum(
        max(1, len(item.get("versions") or []))
        for item in (char_art.get("characters") or []) + (char_art.get("settings") or [])
        if isinstance(item, dict) and (item.get("selected") or item.get("versions"))
    )
    sb_eps = (artifacts.get("storyboard") or {}).get("episodes") or []
    sb_segments = sum(len(ep.get("segments") or []) for ep in sb_eps if isinstance(ep, dict))

    ref_versions = sum(
        max(1, len(item.get("versions") or []))
        for item in (artifacts.get("reference_generation") or {}).get("scenes") or []
        if isinstance(item, dict) and (item.get("selected") or item.get("versions"))
    )
    clip_versions = sum(
        max(1, len(item.get("versions") or []))
        for item in (artifacts.get("video_generation") or {}).get("clips") or []
        if isinstance(item, dict) and (item.get("selected") or item.get("versions"))
    )
    final_count = len((artifacts.get("post_production") or {}).get("final_videos") or [])

    llm_unit = _lookup_price(LLM_STAGE_UNIT_CNY, llm_model, 0.10)
    vlm_unit = _lookup_price(VLM_EVAL_UNIT_CNY, vlm_model, 0.03)
    t2i_unit = _lookup_price(IMAGE_UNIT_CNY, image_t2i, 0.22)
    it2i_unit = _lookup_price(IMAGE_UNIT_CNY, image_it2i, 0.22)
    vid_unit = _lookup_price(VIDEO_CLIP_UNIT_CNY, video_model, 1.80)
    effective_vid_unit = round(
        vid_unit * RESOLUTION_MULTIPLIER.get(video_resolution, 1.0) * MODE_MULTIPLIER.get(video_mode, 1.0),
        2,
    )

    stages = [
        {
            "stage": "script_generation",
            "label": "1. 宣传策划与剧本",
            "model": llm_model,
            "units": f"{script_eps} 集",
            "cost_cny": round(script_eps * llm_unit * 2.5, 2),
        },
        {
            "stage": "character_design",
            "label": "2. 角色与场景资产",
            "model": image_t2i,
            "units": f"{char_versions} 张生成图（含历史版本）",
            "cost_cny": round(char_versions * (t2i_unit + vlm_unit), 2),
        },
        {
            "stage": "storyboard",
            "label": "3. 分镜与站位连续性",
            "model": llm_model,
            "units": f"{sb_segments} 个镜头片段",
            "cost_cny": round(len(sb_eps) * llm_unit * 2.0, 2),
        },
        {
            "stage": "reference_generation",
            "label": "4. 首帧参考图",
            "model": image_it2i,
            "units": f"{ref_versions} 张参考图（含历史版本）",
            "cost_cny": round(ref_versions * (it2i_unit + vlm_unit), 2),
        },
        {
            "stage": "video_generation",
            "label": "5. 视频片段",
            "model": video_model,
            "units": f"{clip_versions} 段生成视频（含重试版本）",
            "cost_cny": round(clip_versions * effective_vid_unit, 2),
        },
        {
            "stage": "post_production",
            "label": "6. 后期成片与适老化字幕",
            "model": "本地 FFmpeg + Edge-TTS",
            "units": f"{final_count} 集成片",
            "cost_cny": 0.0,
        },
    ]

    estimated_equivalent = round(sum(s["cost_cny"] for s in stages), 2)
    actual_billed = 0.0 if is_demo else estimated_equivalent

    return {
        "currency": "CNY",
        "is_demo": is_demo,
        "actual_billed_cny": actual_billed,
        "estimated_equivalent_cny": estimated_equivalent,
        "stages": stages,
        "note": (
            "当前为免 Key 演示会话，本地实际 API 花费为 ¥0.00（上表展示真实调用同等规模模型时的参考花费）。"
            if is_demo
            else "按当前会话各阶段实际产出的资产版本数（含重试）估算累计 API 花费。"
        ),
    }
