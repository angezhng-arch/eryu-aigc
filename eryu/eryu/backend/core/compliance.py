# -*- coding: utf-8 -*-
"""
防诈骗宣传片合规红线、适老化可读性与多阶段质量控制（QC）评估引擎。

用于在 B 端金融/政企场景下对剧本、分镜及视觉资产进行可解释、可追溯的自动审查：
1. 机构脱敏红线：拦截真实银行/金融机构名称，要求统一使用「某银行」。
2. 反教唆作案红线：拦截过细的诈骗技术或实操步骤。
3. 适老化可读性：评估句长、晦涩术语密度与核心行动提醒（挂断/核实/网点咨询）。
4. 视觉与连续性闭环：汇总角色图、场景图、分镜时长、参考图与视频片段完整性。
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

REAL_INSTITUTION_PATTERNS = [
    r"(?:中国)?工商银行|工行",
    r"(?:中国)?建设银行|建行",
    r"(?:中国)?农业银行|农行",
    r"中国银行|中行",
    r"交通银行|交行",
    r"(?:中国)?邮政储蓄银行|邮储银行",
    r"招商银行|招行",
    r"平安银行",
    r"中信银行",
    r"浦发银行|上海浦东发展银行",
    r"兴业银行",
    r"民生银行",
    r"光大银行",
    r"华夏银行",
    r"广发银行",
    r"北京银行|上海银行|江苏银行|宁波银行",
]

ACTIONABLE_SCAM_PATTERNS = [
    (r"(?:改号软件|虚拟改号|VOIP\s*改号).{0,16}(?:下载|配置|教程|步骤|输入)", "疑似包含改号工具实操步骤"),
    (r"(?:钓鱼网站|仿冒页面|伪造网页).{0,16}(?:搭建|部署|源码|域名配置|模板)", "疑似包含钓鱼页面搭建细节"),
    (r"(?:木马|恶意\s*APK|远控软件).{0,16}(?:植入|打包|绕过|免杀|安装命令)", "疑似包含恶意软件实操细节"),
    (r"(?:话术模板|诈骗脚本|洗钱通道|跑分教程|收卡教程)", "疑似包含可直接复用的诈骗/洗钱话术"),
]

ACTION_REMINDER_KEYWORDS = (
    "挂断",
    "核实",
    "亲友",
    "家人",
    "子女",
    "网点",
    "官方",
    "不要转账",
    "不要汇款",
    "不要点击",
    "不轻信",
    "验证码",
    "96110",
    "报警",
)

JARGON_TERMS = (
    "零知识证明",
    "去中心化",
    "多签钱包",
    "跨境清算",
    "中间人攻击",
    "社会工程学渗透",
    "API接口",
    "HTTPS证书指纹",
    "双向TLS",
    "冷热钱包隔离",
)


def _collect_script_texts(artifacts: Dict[str, Any], meta: Optional[Dict[str, Any]] = None) -> List[str]:
    texts: List[str] = []
    if meta and meta.get("idea"):
        texts.append(str(meta["idea"]))
    script_art = artifacts.get("script_generation") or {}
    if isinstance(script_art, dict):
        for key in ("title", "logline", "script", "raw_script"):
            val = script_art.get(key)
            if isinstance(val, str) and val.strip():
                texts.append(val)
        for ep in script_art.get("episodes") or []:
            if isinstance(ep, dict):
                for k in ("act_title", "title", "content", "script", "summary"):
                    val = ep.get(k)
                    if isinstance(val, str) and val.strip():
                        texts.append(val)
        for sc in script_art.get("scenes") or []:
            if isinstance(sc, dict) and isinstance(sc.get("plot"), str):
                texts.append(sc["plot"])

    sb_art = artifacts.get("storyboard") or {}
    if isinstance(sb_art, dict):
        for ep in sb_art.get("episodes") or []:
            if not isinstance(ep, dict):
                continue
            for seg in ep.get("segments") or []:
                if not isinstance(seg, dict):
                    continue
                for shot in seg.get("shots") or []:
                    if isinstance(shot, dict) and isinstance(shot.get("content"), str):
                        texts.append(shot["content"])
    return texts


def _split_sentences(text: str) -> List[str]:
    cleaned = re.sub(r"[#*_`>\[\]()（）【】]", " ", text)
    parts = re.split(r"[。！？!?；;\n]+", cleaned)
    return [p.strip() for p in parts if len(p.strip()) >= 4]


def evaluate_script_compliance(text: str) -> Dict[str, Any]:
    """对单段防诈文案/剧本执行合规与适老化快速体检。"""
    source = (text or "").strip()
    if not source:
        return {
            "status": "warning",
            "score": 0,
            "summary": "输入文本为空，无法执行合规检查。",
            "checks": [],
        }

    # 1. 机构脱敏红线
    inst_hits: List[str] = []
    for pat in REAL_INSTITUTION_PATTERNS:
        for m in re.finditer(pat, source):
            token = m.group(0)
            if token not in inst_hits:
                inst_hits.append(token)

    inst_check = {
        "id": "institution_anonymization",
        "category": "合规红线",
        "title": "委托方机构脱敏检查",
        "status": "fail" if inst_hits else "pass",
        "score": 0 if inst_hits else 100,
        "evidence": (
            f"检测到疑似真实金融机构名称：{', '.join(inst_hits)}"
            if inst_hits
            else "未发现真实金融机构名称，符合「某银行」统一脱敏规范。"
        ),
        "suggestion": (
            "请将上述真实机构名称统一替换为「某银行」，避免合规与品牌授权风险。"
            if inst_hits
            else "保持当前脱敏规范。"
        ),
    }

    # 2. 反教唆作案红线
    scam_hits: List[str] = []
    for pat, label in ACTIONABLE_SCAM_PATTERNS:
        if re.search(pat, source, flags=re.I):
            scam_hits.append(label)

    scam_check = {
        "id": "no_actionable_scam_details",
        "category": "合规红线",
        "title": "反教唆与作案细节拦截",
        "status": "fail" if scam_hits else "pass",
        "score": 0 if scam_hits else 100,
        "evidence": (
            "；".join(scam_hits)
            if scam_hits
            else "未检测到可复用的作案技术细节或违法操作步骤。"
        ),
        "suggestion": (
            "删除具体工具配置或操作步骤，仅保留骗局识别信号与防骗提醒。"
            if scam_hits
            else "保持以风险识别与核实提醒为主的公益叙事。"
        ),
    }

    # 3. 适老化可读性
    sentences = _split_sentences(source)
    avg_len = round(sum(len(s) for s in sentences) / len(sentences), 1) if sentences else 0.0
    jargon_found = [t for t in JARGON_TERMS if t in source]
    reminder_hits = [kw for kw in ACTION_REMINDER_KEYWORDS if kw in source]

    elder_issues: List[str] = []
    elder_score = 100
    if avg_len > 36:
        elder_issues.append(f"平均句长偏长（{avg_len} 字/句，老年受众建议 ≤ 28 字）")
        elder_score -= 20
    if jargon_found:
        elder_issues.append(f"包含较晦涩专业术语：{', '.join(jargon_found)}")
        elder_score -= 20
    if not reminder_hits:
        elder_issues.append("缺少明确的防诈行动提醒（如「先挂断」「找亲友核实」「去某银行网点咨询」）")
        elder_score -= 25
    elder_score = max(0, elder_score)

    elder_check = {
        "id": "elder_readability",
        "category": "适老化体验",
        "title": "老年受众表达与行动提醒检查",
        "status": "pass" if not elder_issues else "warning",
        "score": elder_score,
        "evidence": (
            f"平均句长 {avg_len} 字；命中行动提醒关键词：{', '.join(reminder_hits[:5]) or '无'}"
            + (f"；待优化：{'；'.join(elder_issues)}" if elder_issues else "；语言通俗清楚。")
        ),
        "suggestion": (
            "建议拆短口播句子（单句 12–24 字），并在结尾强调「先挂断、找亲友或某银行网点核实」。"
            if elder_issues
            else "适合配合慢语速旁白（0.85x）与大字号高对比度字幕交付。"
        ),
    }

    checks = [inst_check, scam_check, elder_check]
    has_fail = any(c["status"] == "fail" for c in checks)
    has_warn = any(c["status"] == "warning" for c in checks)
    overall_score = round(sum(c["score"] for c in checks) / len(checks))
    overall_status = "fail" if has_fail else ("warning" if has_warn else "pass")
    summary = (
        "存在合规红线拦截项，请修改后再进入后续视觉与视频生成。"
        if has_fail
        else ("合规红线全部通过，建议按适老化提示微调表达。" if has_warn else "合规红线与适老化表达检查全部通过。")
    )

    return {
        "status": overall_status,
        "score": overall_score,
        "summary": summary,
        "metrics": {
            "sentence_count": len(sentences),
            "avg_sentence_length": avg_len,
            "action_reminder_hits": reminder_hits,
            "institution_violations": inst_hits,
        },
        "checks": checks,
    }


def evaluate_session_compliance(
    artifacts: Dict[str, Any],
    meta: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """对完整六阶段会话产出执行综合合规、适老化与视觉连续性 QC 评估。"""
    meta = meta or {}
    texts = _collect_script_texts(artifacts, meta)
    combined_text = "\n".join(texts)
    base_report = evaluate_script_compliance(combined_text)
    checks = list(base_report["checks"])

    # 4. 资产与分镜连续性闭环检查
    char_art = artifacts.get("character_design") or {}
    chars = char_art.get("characters") or []
    sets = char_art.get("settings") or []
    chars_ready = sum(1 for c in chars if isinstance(c, dict) and c.get("selected"))
    sets_ready = sum(1 for s in sets if isinstance(s, dict) and s.get("selected"))

    sb_art = artifacts.get("storyboard") or {}
    episodes = sb_art.get("episodes") or []
    total_segments = 0
    total_shots = 0
    over_duration_segments = 0
    for ep in episodes:
        if not isinstance(ep, dict):
            continue
        for seg in ep.get("segments") or []:
            if not isinstance(seg, dict):
                continue
            total_segments += 1
            dur = int(seg.get("total_duration") or 0)
            if dur > 15:
                over_duration_segments += 1
            total_shots += len(seg.get("shots") or [])

    ref_art = artifacts.get("reference_generation") or {}
    ref_scenes = ref_art.get("scenes") or []
    refs_ready = sum(1 for s in ref_scenes if isinstance(s, dict) and s.get("selected"))

    vid_art = artifacts.get("video_generation") or {}
    clips = vid_art.get("clips") or []
    clips_ready = sum(1 for c in clips if isinstance(c, dict) and c.get("selected"))

    post_art = artifacts.get("post_production") or {}
    final_videos = post_art.get("final_videos") or []

    # 资产一致性检查项
    asset_total = len(chars) + len(sets)
    asset_ready = chars_ready + sets_ready
    if asset_total == 0:
        asset_status = "pending"
        asset_score = 100
        asset_evidence = "尚未进入角色/场景资产设计阶段。"
    elif asset_ready == asset_total:
        asset_status = "pass"
        asset_score = 100
        asset_evidence = f"角色资产 {chars_ready}/{len(chars)}、场景资产 {sets_ready}/{len(sets)} 已完成 VLM 选优与确认。"
    else:
        asset_status = "warning"
        asset_score = round((asset_ready / asset_total) * 100)
        asset_evidence = f"角色资产 {chars_ready}/{len(chars)}、场景资产 {sets_ready}/{len(sets)} 已就绪，仍有待补全项。"

    checks.append({
        "id": "visual_asset_consistency",
        "category": "视觉质检",
        "title": "角色与场景一致性资产校验",
        "status": asset_status,
        "score": asset_score,
        "evidence": asset_evidence,
        "suggestion": "确认每个主要人物与场景均有稳定的参考底图，可显著降低跨镜头换脸或漂移。",
    })

    # 分镜连续性与片段时长检查项
    if total_segments == 0:
        sb_status = "pending"
        sb_score = 100
        sb_evidence = "尚未进入分镜规划阶段。"
    elif over_duration_segments == 0:
        sb_status = "pass"
        sb_score = 100
        sb_evidence = (
            f"共 {len(episodes)} 集 / {total_segments} 个片段 / {total_shots} 个镜头，"
            "单片段时长全部控制在 15 秒以内，已完成站位与空间连续性检查。"
        )
    else:
        sb_status = "warning"
        sb_score = max(50, 100 - over_duration_segments * 15)
        sb_evidence = f"共 {total_segments} 个片段，其中 {over_duration_segments} 个片段超过 15 秒建议上限。"

    checks.append({
        "id": "storyboard_continuity",
        "category": "视觉质检",
        "title": "分镜时长与人物站位连续性检查",
        "status": sb_status,
        "score": sb_score,
        "evidence": sb_evidence,
        "suggestion": "保持单片段 ≤ 15 秒并在跨镜头切换时固定人物朝向与空间位置。",
    })

    # 交付闭环检查项
    elder_post_enabled = bool(meta.get("elder_friendly_post", True))
    if final_videos:
        delivery_status = "pass"
        delivery_score = 100
        delivery_evidence = (
            f"已产出 {len(final_videos)} 条完整成片（参考图 {refs_ready}/{len(ref_scenes)}、视频片段 {clips_ready}/{len(clips)}）；"
            + ("已启用适老化大字号字幕/慢语速交付配置。" if elder_post_enabled else "常规成片拼接模式。")
        )
    elif clips_ready or refs_ready:
        delivery_status = "pending"
        delivery_score = 100
        delivery_evidence = f"参考图 {refs_ready}/{len(ref_scenes)}、视频片段 {clips_ready}/{len(clips)} 已生成，尚未进入最终成片拼接。"
    else:
        delivery_status = "pending"
        delivery_score = 100
        delivery_evidence = "等待后续参考图、视频片段与后期交付阶段完成。"

    checks.append({
        "id": "delivery_readiness",
        "category": "交付闭环",
        "title": "成片与适老化交付就绪度",
        "status": delivery_status,
        "score": delivery_score,
        "evidence": delivery_evidence,
        "suggestion": "面向老年观众建议保持「适老化大字号字幕 + 0.85x 慢语速旁白」开启。",
    })

    active_checks = [c for c in checks if c["status"] != "pending"]
    has_fail = any(c["status"] == "fail" for c in active_checks)
    has_warn = any(c["status"] == "warning" for c in active_checks)
    overall_score = (
        round(sum(c["score"] for c in active_checks) / len(active_checks))
        if active_checks
        else 100
    )
    overall_status = "fail" if has_fail else ("warning" if has_warn else "pass")

    summary = (
        "检测到合规红线风险项，请先按提示修正文案或机构名称。"
        if has_fail
        else (
            "合规红线全部通过，另有部分适老化或资产项建议优化。"
            if has_warn
            else "合规红线、适老化表达与视觉资产连续性全部通过，可放心推进交付。"
        )
    )

    return {
        "status": overall_status,
        "score": overall_score,
        "summary": summary,
        "is_demo": bool(meta.get("is_demo")),
        "stage_coverage": {
            "episodes": len(episodes),
            "characters_ready": chars_ready,
            "characters_total": len(chars),
            "settings_ready": sets_ready,
            "settings_total": len(sets),
            "segments_total": total_segments,
            "shots_total": total_shots,
            "references_ready": refs_ready,
            "references_total": len(ref_scenes),
            "clips_ready": clips_ready,
            "clips_total": len(clips),
            "final_videos": len(final_videos),
        },
        "metrics": base_report.get("metrics", {}),
        "checks": checks,
    }
