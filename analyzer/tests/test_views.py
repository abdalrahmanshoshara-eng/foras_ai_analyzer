import json

from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(AI_PROVIDER="mock")
class AnalyzerViewTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("analyzer:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "محلل الفرص الذكي")

    def test_analyze_api_returns_structured_result(self):
        description = (
            "تعلن جامعة أوروبية عن منحة لدراسة الطاقة المتجددة للطلاب الدوليين. "
            "يشترط إجادة اللغة الإنجليزية وتقديم خطاب دافع وسيرة ذاتية. "
            "الموعد النهائي: 15-03-2026."
        )

        response = self.client.post(
            reverse("analyzer:analyze_opportunity"),
            data=json.dumps({"description": description}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["provider"], "mock")
        self.assertIn("analysis", payload)
        self.assertIn("summary", payload["analysis"])
        self.assertIn("tags", payload["analysis"])

    def test_analyze_api_rejects_short_text(self):
        response = self.client.post(
            reverse("analyzer:analyze_opportunity"),
            data=json.dumps({"description": "قصير جدا"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()["ok"])

    def test_analyze_api_rejects_invalid_json(self):
        response = self.client.post(
            reverse("analyzer:analyze_opportunity"),
            data="{invalid json",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()["ok"])
