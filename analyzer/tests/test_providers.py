from django.test import SimpleTestCase

from analyzer.services.providers import MockAIProvider, _extract_json_object


class JsonExtractionTests(SimpleTestCase):
    def test_extracts_plain_json(self):
        data = _extract_json_object('{"title": "test"}')
        self.assertEqual(data["title"], "test")

    def test_extracts_json_from_markdown_fence(self):
        data = _extract_json_object('```json\n{"title": "test"}\n```')
        self.assertEqual(data["title"], "test")


class MockAIProviderTests(SimpleTestCase):
    def test_returns_valid_analysis(self):
        description = (
            "تعلن مؤسسة تعليمية عن منحة للطلاب في مجال الطاقة المتجددة في ألمانيا. "
            "يشترط إجادة اللغة الإنجليزية وتقديم السيرة الذاتية. الموعد النهائي: 15-03-2026."
        )

        analysis = MockAIProvider().analyze(description)

        self.assertEqual(analysis.opportunity_type, "منحة")
        self.assertIn("الطاقة المتجددة", analysis.tags)
        self.assertIn("ألمانيا", analysis.countries)
        self.assertGreaterEqual(analysis.confidence, 0)
        self.assertLessEqual(analysis.confidence, 100)
