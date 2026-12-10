# -*- coding: utf-8 -*-
"""Unit tests for compliance guardrails, cost estimator, and zero-key demo session."""

import os
import sys
import unittest

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from core.compliance import evaluate_script_compliance, evaluate_session_compliance
from core.cost_estimator import calculate_session_cost, estimate_project_cost


class TestComplianceEngine(unittest.TestCase):
    def test_clean_anti_fraud_script_passes(self):
        script = (
            "陈阿姨收到自称客服的陌生短信，对方催她点击不明链接。"
            "陈阿姨没有轻信，先挂断电话，再到某银行社区网点当面核实。"
            "提醒老年朋友：不点陌生链接，不报验证码。"
        )
        report = evaluate_script_compliance(script)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["metrics"]["institution_violations"], [])

    def test_real_bank_name_is_blocked(self):
        script = "有疑问请到招商银行网点咨询，不要给陌生人转账。"
        report = evaluate_script_compliance(script)
        self.assertEqual(report["status"], "fail")
        self.assertIn("招商银行", report["metrics"]["institution_violations"])

    def test_actionable_scam_steps_are_blocked(self):
        script = "本片演示钓鱼网站搭建源码和域名配置，提醒大家小心。"
        report = evaluate_script_compliance(script)
        self.assertEqual(report["status"], "fail")
        scam_check = next(c for c in report["checks"] if c["id"] == "no_actionable_scam_details")
        self.assertEqual(scam_check["status"], "fail")

    def test_missing_action_reminder_warns(self):
        script = "这是一个社区故事，大家在公园散步聊天。"
        report = evaluate_script_compliance(script)
        self.assertEqual(report["status"], "warning")

    def test_session_evaluation_includes_visual_checks(self):
        artifacts = {
            "script_generation": {
                "episodes": [{"act_title": "防诈提醒", "content": "收到陌生来电先挂断，找亲友或某银行网点核实。"}]
            },
            "character_design": {
                "characters": [{"id": "c1", "selected": "code/result/image/c1.png"}],
                "settings": [{"id": "s1", "selected": "code/result/image/s1.png"}],
            },
            "storyboard": {
                "episodes": [
                    {
                        "episode_number": 1,
                        "segments": [
                            {"segment_id": "seg_1_1", "total_duration": 6, "shots": [{"shot_number": 1, "content": "陈阿姨挂断电话。"}]}
                        ],
                    }
                ]
            },
            "reference_generation": {"scenes": [{"id": "seg_1_1", "selected": "code/result/image/r1.png"}]},
            "video_generation": {"clips": [{"id": "seg_1_1", "selected": "code/result/video/v1.mp4"}]},
            "post_production": {"final_videos": [{"episode": 1, "path": "code/result/video/out.mp4"}]},
        }
        report = evaluate_session_compliance(artifacts, {"elder_friendly_post": True})
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["score"], 100)
        self.assertEqual(len(report["checks"]), 6)


class TestCostEstimator(unittest.TestCase):
    def test_pre_generation_estimate_and_budget_alert(self):
        est = estimate_project_cost(
            {
                "episodes": 4,
                "llm_model": "qwen3.5-plus",
                "image_t2i_model": "doubao-seedream-5-0-260128",
                "video_first_frame_model": "wan2.7-i2v",
                "video_resolution": "1080P",
                "budget_cny": 20.0,
            }
        )
        self.assertEqual(est["currency"], "CNY")
        self.assertEqual(len(est["stages"]), 6)
        self.assertTrue(est["over_budget"])
        self.assertGreater(est["total_estimated_cny"], 20.0)
        self.assertEqual(est["stages"][5]["cost_cny"], 0.0)

    def test_demo_session_cost_is_zero_billed(self):
        cost = calculate_session_cost(
            {
                "script_generation": {"episodes": [{}]},
                "video_generation": {"clips": [{"id": "1", "selected": "a.mp4", "versions": ["a.mp4"]}]},
            },
            {"is_demo": True},
        )
        self.assertTrue(cost["is_demo"])
        self.assertEqual(cost["actual_billed_cny"], 0.0)
        self.assertGreater(cost["estimated_equivalent_cny"], 0.0)


if __name__ == "__main__":
    unittest.main()
