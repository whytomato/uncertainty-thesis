"""Replay the archived OTel observation with only files in this checkout."""
from pathlib import Path
import runpy
import unittest


EXPERIMENTS = Path(__file__).resolve().parents[1] / "experiments"
CASE = EXPERIMENTS / "2026-11-12-迟到写入不确定性建模示例"
TRACE = EXPERIMENTS / "2026-11-16/behavior-pilot/fixtures/otel-test-190338-8e1c.json"


class LateWriteArchive(unittest.TestCase):
    def test_error_followed_by_a_later_observed_write(self):
        extract = runpy.run_path(str(CASE / "extract_example.py"))["extract"]
        early = extract(TRACE, through=13)["uncertainty_annotations"]
        self.assertEqual(early["outer_http_status"], 200)
        self.assertTrue(early["tool_content_error_observed"])
        self.assertEqual(early["cart_value_change_after_error"]["status"],
                         "not_observed_in_visible_prefix")
        self.assertFalse(early["can_conclude_no_future_write"])

        observation = extract(TRACE)["uncertainty_annotations"]
        self.assertEqual(observation["cart_value_change_after_error"]["evidence"], ["/16"])
        self.assertEqual(observation["store_bytes_change_after_error"]["evidence"], ["/17"])
        self.assertIsNone(observation["unique_causal_attribution_to_this_attempt"]["value"])
        self.assertIsNone(observation["future_write_probability"]["value"])
