# -*- coding: utf-8 -*-
"""
免 API Key 演示模式（Zero-Key Demo Session）生成器。

本地使用 Pillow + FFmpeg 实时合成一套完整的「某银行老年人防诈骗宣传片」六阶段演示会话：
- 无需配置任何 LLM / 图像 / 视频 API Key
- 零第三方版权/水印资产，100% 本地原创生成可查看图片、可播放分镜视频与带适老化大字幕成片
- 启动后访客可完整浏览并体验 6 个阶段、合规与 VLM 质检报告及成本核算
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import time
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

from config import settings
from core.orchestrator import WorkflowStage

logger = logging.getLogger(__name__)

DEMO_SESSION_ID = "demo_anti_fraud_001"

CJK_FONT_CANDIDATES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in CJK_FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _wrap_text(text: str, max_chars: int) -> List[str]:
    lines: List[str] = []
    for para in text.splitlines():
        para = para.strip()
        if not para:
            continue
        while len(para) > max_chars:
            lines.append(para[:max_chars])
            para = para[max_chars:]
        if para:
            lines.append(para)
    return lines


def _render_demo_card(
    out_path: str,
    *,
    tag: str,
    title: str,
    subtitle: str,
    bullets: List[str],
    palette: Tuple[Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int]],
    size: Tuple[int, int] = (1280, 720),
) -> str:
    """使用 Pillow 渲染清爽现代的分镜/资产卡片图（无外部依赖、无水印）。"""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    w, h = size
    bg_top, bg_bot, accent = palette

    img = Image.new("RGB", (w, h), bg_top)
    draw = ImageDraw.Draw(img)

    # 柔和渐变背景
    for y in range(h):
        ratio = y / max(1, h - 1)
        r = int(bg_top[0] * (1 - ratio) + bg_bot[0] * ratio)
        g = int(bg_top[1] * (1 - ratio) + bg_bot[1] * ratio)
        b = int(bg_top[2] * (1 - ratio) + bg_bot[2] * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # 装饰几何层
    draw.rounded_rectangle([44, 40, w - 44, h - 40], radius=28, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    draw.rounded_rectangle([44, 40, w - 44, 136], radius=28, fill=accent)
    draw.rectangle([44, 108, w - 44, 138], fill=accent)

    font_tag = _load_font(22)
    font_title = _load_font(42)
    font_sub = _load_font(26)
    font_body = _load_font(24)
    font_foot = _load_font(20)

    # 顶部栏
    draw.text((84, 68), tag, fill=(240, 253, 250), font=font_tag)
    draw.text((w - 310, 70), "二瑜 Eryu · Demo 资产", fill=(224, 242, 254), font=font_foot)

    # 标题与副标题
    draw.text((84, 174), title, fill=(15, 23, 42), font=font_title)
    draw.text((84, 238), subtitle, fill=(71, 85, 105), font=font_sub)

    # 分隔线
    draw.line([(84, 290), (w - 84, 290)], fill=(226, 232, 240), width=2)

    # 要点列表
    y_cursor = 324
    for idx, bullet in enumerate(bullets, 1):
        draw.rounded_rectangle([84, y_cursor + 4, 118, y_cursor + 38], radius=10, fill=accent)
        draw.text((95, y_cursor + 6), str(idx), fill=(255, 255, 255), font=font_foot)
        wrapped = _wrap_text(bullet, 34)
        for line in wrapped:
            draw.text((138, y_cursor + 4), line, fill=(30, 41, 59), font=font_body)
            y_cursor += 38
        y_cursor += 16

    # 底部提示条（适老化大字号安全提示）
    draw.rounded_rectangle([84, h - 122, w - 84, h - 66], radius=14, fill=(240, 253, 250), outline=accent, width=2)
    draw.text(
        (110, h - 108),
        "防诈提示：陌生来电先挂断，涉及转账找亲友或到某银行网点当面核实",
        fill=(15, 118, 110),
        font=font_foot,
    )

    img.save(out_path, format="PNG")
    return out_path


def _render_demo_clip_mp4(image_path: str, out_mp4: str, duration: int = 4) -> bool:
    """用本地 FFmpeg 将参考帧编码为浏览器可直接播放的 H.264 演示 MP4。"""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-loop", "1",
        "-i", image_path,
        "-f", "lavfi",
        "-i", f"anullsrc=channel_layout=stereo:sample_rate=44100",
        "-t", str(duration),
        "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        "-movflags", "+faststart",
        out_mp4,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        logger.warning("[Demo] ffmpeg clip generation failed: %s", res.stderr[:300])
        return False
    return True


def _concat_demo_mp4(clip_paths: List[str], out_mp4: str) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not clip_paths:
        return False
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    list_file = os.path.join(os.path.dirname(out_mp4), "demo_concat.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for p in clip_paths:
            abs_p = os.path.abspath(p).replace("\\", "/")
            f.write(f"file '{abs_p}'\n")
    cmd = [
        ffmpeg,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        out_mp4,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0


def ensure_demo_session(workflow_engine: Any, force_rebuild: bool = False) -> Dict[str, Any]:
    """创建或复用免 Key 防诈骗宣传片六阶段完整演示会话。"""
    sid = DEMO_SESSION_ID
    code_dir = str(settings.CODE_DIR)
    img_dir = os.path.join(code_dir, "result", "image", sid)
    vid_dir = os.path.join(code_dir, "result", "video", sid)
    out_dir = os.path.join(vid_dir, "output")

    existing = workflow_engine.get_state(sid)
    expected_final = os.path.join(out_dir, f"{sid}_ep1.mp4")
    if existing and not force_rebuild and os.path.exists(expected_final):
        return {
            "session_id": sid,
            "already_exists": True,
            "status": "completed",
            "title": "警惕「账户异常」冒充客服诈骗",
        }

    # 1. 生成角色与场景图（4张）
    char1_abs = os.path.join(img_dir, "char_chen_v1.png")
    char2_abs = os.path.join(img_dir, "char_lin_v1.png")
    set1_abs = os.path.join(img_dir, "setting_home_v1.png")
    set2_abs = os.path.join(img_dir, "setting_bank_v1.png")

    _render_demo_card(
        char1_abs,
        tag="阶段 2 · 角色资产（VLM 选优通过）",
        title="陈阿姨（68 岁 · 退休教师）",
        subtitle="角色定位：老年受众代表 · 温和、谨慎但易被「账户异常」话术制造紧迫感",
        bullets=[
            "造型规范：银白短发、浅米色针织开衫、老花镜挂绳，面容亲切自然",
            "镜头一致性锚点：全程保持浅米色上衣与柔和暖光，避免跨镜换装",
            "情绪弧线：接到电话惊慌 → 听从提醒冷静挂断 → 网点核实后安心微笑",
        ],
        palette=((240, 253, 250), (224, 242, 254), (13, 148, 136)),
    )
    _render_demo_card(
        char2_abs,
        tag="阶段 2 · 角色资产（VLM 选优通过）",
        title="小林（29 岁 · 某银行社区网点大堂经理）",
        subtitle="角色定位：权威防诈提醒者 · 语速平缓、耐心清晰",
        bullets=[
            "造型规范：深蓝职业套装、简洁工牌（无真实机构标识，仅标注「某银行」）",
            "表达规范：短句慢语速，核心动作拆成三步「不点链接、先挂断、当面查」",
            "合规核验：全程未提及任何真实银行名称或具体作案手法",
        ],
        palette=((239, 246, 255), (224, 231, 255), (37, 99, 235)),
    )
    _render_demo_card(
        set1_abs,
        tag="阶段 2 · 场景资产（VLM 选优通过）",
        title="场景一：陈阿姨家客厅（日 · 内）",
        subtitle="明亮温馨的居家客厅，茶几上放着老花镜与手机",
        bullets=[
            "空间布局：左侧窗台自然采光，中间布艺沙发，右侧木质茶几与座机电话",
            "适老化视觉要点：画面简洁、主体对比度高，留出底部 18% 大字号字幕安全区",
        ],
        palette=((255, 251, 235), (254, 243, 199), (217, 119, 6)),
    )
    _render_demo_card(
        set2_abs,
        tag="阶段 2 · 场景资产（VLM 选优通过）",
        title="场景二：某银行社区服务网点（日 · 内）",
        subtitle="敞亮整洁的咨询台与老年人爱心防诈提示立牌",
        bullets=[
            "视觉脱敏：门头与立牌统一显示「某银行社区网点 · 老年人防诈骗咨询处」",
            "镜头光线：温暖自然光，避免冷冰冰的科技风，增强老年观众亲切感",
        ],
        palette=((240, 253, 244), (220, 252, 231), (5, 150, 105)),
    )

    # 2. 生成首帧参考图（3个镜头片段）
    ref1_abs = os.path.join(img_dir, "ref_seg_1_1_v1.png")
    ref2_abs = os.path.join(img_dir, "ref_seg_1_2_v1.png")
    ref3_abs = os.path.join(img_dir, "ref_seg_1_3_v1.png")

    _render_demo_card(
        ref1_abs,
        tag="阶段 4 · 首帧参考图 · 镜头 1-1（0–5s）",
        title="中景 · 陌生来电制造焦虑",
        subtitle="陈阿姨在客厅看手机，屏幕上收到一条「账户异常」陌生短信",
        bullets=[
            "画面：平视中景，陈阿姨坐在沙发右侧，手握手机微微皱眉",
            "旁白（0.85x 慢语速）：突然收到「账户异常」短信，对方催你马上点链接？",
            "站位检查：陈阿姨朝向画面左前方，与下一镜回拨动作空间连贯",
        ],
        palette=((248, 250, 252), (226, 232, 240), (15, 118, 110)),
    )
    _render_demo_card(
        ref2_abs,
        tag="阶段 4 · 首帧参考图 · 镜头 1-2（5–10s）",
        title="近景 · 停下来，先挂断不点击",
        subtitle="陈阿姨没有点开不明链接，而是按下挂断键并给家人打电话核实",
        bullets=[
            "画面：平视近景，清晰拍到陈阿姨果断挂断陌生来电，拿起一旁记录本",
            "旁白（0.85x 慢语速）：别慌！凡是催你点链接、要验证码的，先挂断电话。",
            "合规护栏：只呈现「识别与停手」，不展示任何钓鱼网页细节",
        ],
        palette=((239, 246, 255), (219, 234, 254), (29, 78, 216)),
    )
    _render_demo_card(
        ref3_abs,
        tag="阶段 4 · 首帧参考图 · 镜头 1-3（10–15s）",
        title="中景 · 某银行网点当面确认安心",
        subtitle="陈阿姨来到某银行社区网点，大堂经理小林耐心核实账户安全",
        bullets=[
            "画面：中景平视，小林站在咨询台右侧微笑核对，陈阿姨舒展眉头点头",
            "旁白（0.85x 慢语速）：拿不准就问亲友，或到某银行网点当面查，守住养老钱！",
            "大字号结尾字幕：不点陌生链接 · 不报验证码 · 有疑问到某银行网点核实",
        ],
        palette=((240, 253, 244), (209, 250, 229), (4, 120, 87)),
    )

    # 3. 合成真实可播放的 MP4 视频片段与最终成片
    clip1_abs = os.path.join(vid_dir, "clip_1_1_v1.mp4")
    clip2_abs = os.path.join(vid_dir, "clip_1_2_v1.mp4")
    clip3_abs = os.path.join(vid_dir, "clip_1_3_v1.mp4")
    final_abs = expected_final

    _render_demo_clip_mp4(ref1_abs, clip1_abs, duration=5)
    _render_demo_clip_mp4(ref2_abs, clip2_abs, duration=5)
    _render_demo_clip_mp4(ref3_abs, clip3_abs, duration=5)
    _concat_demo_mp4([clip1_abs, clip2_abs, clip3_abs], final_abs)

    # 4. 生成适老化字幕文件 (.srt)
    srt_abs = os.path.join(out_dir, f"{sid}_ep1.srt")
    os.makedirs(out_dir, exist_ok=True)
    with open(srt_abs, "w", encoding="utf-8") as f:
        f.write(
            "1\n00:00:00,000 --> 00:00:05,000\n突然收到「账户异常」短信，催您马上点链接？\n\n"
            "2\n00:00:05,000 --> 00:00:10,000\n别慌！凡是要点不明链接、索要验证码的，先挂断。\n\n"
            "3\n00:00:10,000 --> 00:00:15,000\n有疑问找亲友商量，或到某银行网点当面核实！\n"
        )

    def rel(abs_path: str) -> str:
        return os.path.relpath(abs_path, os.path.dirname(code_dir)).replace("\\", "/")

    idea_text = (
        "制作一部某银行老年人防诈骗公益宣传短片：陈阿姨收到自称客服的「账户异常」陌生短信与电话，"
        "对方催促点击不明链接并索要验证码。短片提醒老年观众先挂断电话、不要点击链接，有疑问找亲友或到某银行网点当面核实。"
    )

    script_content = (
        "剧本名称：警惕「账户异常」冒充客服诈骗\n"
        "第1集-第1场 日 内 陈阿姨家客厅\n"
        "人物：陈阿姨\n"
        "<action>陈阿姨戴着老花镜坐在沙发上，手机响起陌生来电与短信提示。</action>\n"
        "陈阿姨（微皱眉头）：咦，怎么说我的账户异常，还要我马上点链接验证？\n"
        "<action>陈阿姨想起社区防诈提示，没有点击短信链接，果断挂断陌生来电。</action>\n"
        "陈阿姨（冷静自语）：凡是催着点链接、要验证码的，都不能轻信，先挂断再核实。\n\n"
        "第1集-第2场 日 内 某银行社区网点\n"
        "人物：陈阿姨、小林\n"
        "<action>陈阿姨来到某银行社区网点咨询台，大堂经理小林热情接待。</action>\n"
        "小林（语速平缓、耐心）：阿姨您做得特别对！您账户一切正常，千万别点陌生链接。\n"
        "小林（微笑提醒）：以后拿不准，就先挂断，找亲友商量，或者直接来某银行网点当面问。\n"
        "陈阿姨（安心点头）：记住了，不点陌生链接，不报验证码！"
    )

    artifacts: Dict[str, Any] = {
        "script_generation": {
            "session_id": sid,
            "title": "警惕「账户异常」冒充客服诈骗",
            "logline": "陈阿姨收到「账户异常」陌生短信后冷静停手、果断挂断，并前往某银行网点当面核实，守住养老钱。",
            "genre": ["老年人防诈骗", "公益宣传片", "某银行合规科普"],
            "overall_style": "温暖写实 · 适老化大字号字幕",
            "mood": "亲切、清晰、安心",
            "characters": [
                {
                    "character_id": "char_chen",
                    "name": "陈阿姨",
                    "role": "主角",
                    "age": "68岁",
                    "occupation": "退休教师",
                    "description": "银白短发，浅米色针织开衫，戴老花镜挂绳，神情亲切温和。",
                    "personality": ["谨慎", "温和", "乐于接受正确防诈提醒"],
                },
                {
                    "character_id": "char_lin",
                    "name": "小林",
                    "role": "配角",
                    "age": "29岁",
                    "occupation": "某银行社区网点大堂经理",
                    "description": "深蓝色职业套装，佩戴无真实机构标识的「某银行」工牌，语速舒缓耐心。",
                    "personality": ["专业", "耐心", "清晰易懂"],
                },
            ],
            "settings": [
                {
                    "name": "陈阿姨家客厅",
                    "description": "明亮温馨的居家客厅，自然采光，布艺沙发与木质茶几，画面简洁无杂乱元素。",
                },
                {
                    "name": "某银行社区网点",
                    "description": "敞亮整洁的社区服务网点咨询台，摆放「老年人防诈骗提醒」立牌，无真实银行名称。",
                },
            ],
            "episodes": [
                {
                    "episode_number": 1,
                    "act_number": 1,
                    "act_title": "不点陌生链接，网点当面核实",
                    "content": script_content,
                }
            ],
        },
        "character_design": {
            "session_id": sid,
            "characters": [
                {
                    "id": "char_chen",
                    "name": "陈阿姨",
                    "description": "68岁退休教师，银白短发、浅米色针织开衫，温暖写实风格。",
                    "selected": rel(char1_abs),
                    "versions": [rel(char1_abs)],
                    "status": "done",
                },
                {
                    "id": "char_lin",
                    "name": "小林",
                    "description": "29岁某银行社区网点大堂经理，深蓝职业装、亲切耐心。",
                    "selected": rel(char2_abs),
                    "versions": [rel(char2_abs)],
                    "status": "done",
                },
            ],
            "settings": [
                {
                    "id": "set_home",
                    "name": "陈阿姨家客厅",
                    "description": "温暖明亮的居家客厅，自然窗光，简洁构图。",
                    "selected": rel(set1_abs),
                    "versions": [rel(set1_abs)],
                    "status": "done",
                },
                {
                    "id": "set_bank",
                    "name": "某银行社区网点",
                    "description": "整洁亲切的社区咨询台，仅标注「某银行」脱敏标识。",
                    "selected": rel(set2_abs),
                    "versions": [rel(set2_abs)],
                    "status": "done",
                },
            ],
        },
        "storyboard": {
            "session_id": sid,
            "episodes": [
                {
                    "episode_number": 1,
                    "episode_title": "不点陌生链接，网点当面核实",
                    "act_title": "不点陌生链接，网点当面核实",
                    "segments": [
                        {
                            "segment_id": "seg_1_1",
                            "segment_number": 1,
                            "episode_number": 1,
                            "location": "陈阿姨家客厅",
                            "characters": ["陈阿姨"],
                            "total_duration": 5,
                            "shots": [
                                {
                                    "shot_number": 1,
                                    "shot_type": "中景",
                                    "duration": 5,
                                    "content": "平视中景，陈阿姨坐在客厅沙发上收到「账户异常」陌生短信，微微皱眉。",
                                }
                            ],
                        },
                        {
                            "segment_id": "seg_1_2",
                            "segment_number": 2,
                            "episode_number": 1,
                            "location": "陈阿姨家客厅",
                            "characters": ["陈阿姨"],
                            "total_duration": 5,
                            "shots": [
                                {
                                    "shot_number": 1,
                                    "shot_type": "近景",
                                    "duration": 5,
                                    "content": "平视近景，陈阿姨没有点击陌生链接，果断挂断陌生来电，准备联系亲友核实。",
                                }
                            ],
                        },
                        {
                            "segment_id": "seg_1_3",
                            "segment_number": 3,
                            "episode_number": 1,
                            "location": "某银行社区网点",
                            "characters": ["陈阿姨", "小林"],
                            "total_duration": 5,
                            "shots": [
                                {
                                    "shot_number": 1,
                                    "shot_type": "中景",
                                    "duration": 5,
                                    "content": "平视中景，小林在某银行网点咨询台耐心核实账户正常，陈阿姨安心微笑点头。",
                                }
                            ],
                        },
                    ],
                }
            ],
        },
        "reference_generation": {
            "session_id": sid,
            "scenes": [
                {
                    "id": "seg_1_1",
                    "episode": 1,
                    "index": 1,
                    "name": "第1集 · 镜头 1-1（收到陌生短信）",
                    "description": "中景，温暖客厅自然光，陈阿姨看手机收到账户异常短信，画面留出底部字幕安全区。",
                    "selected": rel(ref1_abs),
                    "versions": [rel(ref1_abs)],
                    "status": "done",
                },
                {
                    "id": "seg_1_2",
                    "episode": 1,
                    "index": 2,
                    "name": "第1集 · 镜头 1-2（冷静挂断不点击）",
                    "description": "近景，陈阿姨冷静挂断陌生来电，不点击不明链接，神情沉稳。",
                    "selected": rel(ref2_abs),
                    "versions": [rel(ref2_abs)],
                    "status": "done",
                },
                {
                    "id": "seg_1_3",
                    "episode": 1,
                    "index": 3,
                    "name": "第1集 · 镜头 1-3（某银行网点核实）",
                    "description": "中景，某银行社区网点咨询台，小林微笑讲解防诈三要点，陈阿姨安心点头。",
                    "selected": rel(ref3_abs),
                    "versions": [rel(ref3_abs)],
                    "status": "done",
                },
            ],
        },
        "video_generation": {
            "session_id": sid,
            "clips": [
                {
                    "id": "seg_1_1",
                    "episode": 1,
                    "index": 1,
                    "name": "第1集 · 片段 1-1（收到陌生短信）",
                    "description": "5秒首帧演示片段：收到「账户异常」陌生短信。",
                    "duration": 5,
                    "selected": rel(clip1_abs),
                    "versions": [rel(clip1_abs)],
                    "status": "done",
                },
                {
                    "id": "seg_1_2",
                    "episode": 1,
                    "index": 2,
                    "name": "第1集 · 片段 1-2（冷静挂断不点击）",
                    "description": "5秒首帧演示片段：果断挂断陌生来电，拒绝点击不明链接。",
                    "duration": 5,
                    "selected": rel(clip2_abs),
                    "versions": [rel(clip2_abs)],
                    "status": "done",
                },
                {
                    "id": "seg_1_3",
                    "episode": 1,
                    "index": 3,
                    "name": "第1集 · 片段 1-3（某银行网点核实）",
                    "description": "5秒首帧演示片段：到某银行网点当面核实，守住养老钱。",
                    "duration": 5,
                    "selected": rel(clip3_abs),
                    "versions": [rel(clip3_abs)],
                    "status": "done",
                },
            ],
        },
        "post_production": {
            "session_id": sid,
            "final_video": rel(final_abs),
            "elder_friendly_applied": True,
            "narration_speed": 0.85,
            "final_videos": [
                {
                    "episode": 1,
                    "name": "不点陌生链接，网点当面核实",
                    "path": rel(final_abs),
                    "subtitle_path": rel(srt_abs),
                    "elder_friendly": True,
                }
            ],
        },
    }

    meta = {
        "idea": idea_text,
        "user_textbox_input": idea_text,
        "style": "realistic",
        "video_ratio": "16:9",
        "video_resolution": "720P",
        "episodes": 1,
        "llm_model": "qwen3.5-plus",
        "vlm_model": "qwen3.5-plus",
        "image_t2i_model": "doubao-seedream-5-0-260128",
        "image_it2i_model": "doubao-seedream-5-0-260128",
        "video_model": "wan2.7-i2v",
        "video_first_frame_model": "wan2.7-i2v",
        "video_start_end_model": "wan2.7-i2v",
        "video_reference_model": "wan2.7-r2v",
        "video_generation_mode": "first_frame",
        "enable_concurrency": True,
        "elder_friendly_post": True,
        "narration_speed": 0.85,
        "is_demo": True,
    }

    state = workflow_engine.get_or_create_state(sid)
    state.current_stage = WorkflowStage.COMPLETED
    state.status = "completed"
    state.artifacts = artifacts
    state.meta = meta
    state.error = None
    state.stage_progress = {
        s.value: {"status": "completed", "percent": 100, "message": "演示样例已就绪"}
        for s in (
            WorkflowStage.SCRIPT_GENERATION,
            WorkflowStage.CHARACTER_DESIGN,
            WorkflowStage.STORYBOARD,
            WorkflowStage.REFERENCE_GENERATION,
            WorkflowStage.VIDEO_GENERATION,
            WorkflowStage.POST_PRODUCTION,
        )
    }
    workflow_engine.save_session_to_disk(sid, meta=meta)

    return {
        "session_id": sid,
        "already_exists": False,
        "status": "completed",
        "title": "警惕「账户异常」冒充客服诈骗",
        "created_at": time.time(),
    }
