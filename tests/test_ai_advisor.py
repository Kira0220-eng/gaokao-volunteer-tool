import unittest

from backend.ai_advisor import build_fallback_advice, sanitize_ai_text


class AiAdvisorTests(unittest.TestCase):
    def test_sanitize_ai_text_replaces_forbidden_promises(self):
        text = sanitize_ai_text("这个方案稳录，基本必上，不需要再查官方。")

        self.assertNotIn("稳录", text)
        self.assertNotIn("必上", text)
        self.assertIn("需结合官方信息核验", text)

    def test_build_fallback_advice_is_safe_when_api_key_missing(self):
        advice = build_fallback_advice(
            {"score": 600, "rank": 25000, "subject": "物理", "majorPreference": "计算机"},
            {"aspire": [{}], "stable": [{}], "safe": [{}]},
        )

        self.assertIn("AI建议暂不可用", advice["title"])
        self.assertIn("仅供参考", advice["sections"][-1]["content"])


if __name__ == "__main__":
    unittest.main()
