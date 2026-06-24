from django.test import SimpleTestCase

from analyzer.services.providers import _normalize_analysis_payload
from analyzer.services.schemas import OpportunityAnalysis


class GeminiPayloadNormalizationTests(SimpleTestCase):
    def test_normalizes_english_labels_and_string_lists(self):
        raw_payload = {
            "title_suggestion": "Renewable energy scholarship",
            "summary": "منحة للطلاب المهتمين بالطاقة المتجددة في أوروبا.",
            "opportunity_type": "scholarship",
            "tags": "energy, sustainability",
            "target_audience": "students, graduates",
            "countries": "Germany, Netherlands",
            "deadline": "15/03/2026",
            "urgency": "soon",
            "eligibility": "English language, CV",
            "application_steps": "Prepare documents, Apply online",
            "why_relevant": "مناسبة للشباب المهتمين بالدراسة والاستدامة.",
            "confidence": "88%",
            "extra_field_from_model": "should be ignored",
        }

        normalized = _normalize_analysis_payload(
            raw_payload,
            "منحة لدراسة الطاقة المتجددة في ألمانيا وهولندا للطلاب الدوليين.",
        )
        analysis = OpportunityAnalysis.model_validate(normalized)

        self.assertEqual(analysis.opportunity_type, "منحة")
        self.assertEqual(analysis.urgency, "قريبة")
        self.assertGreaterEqual(len(analysis.tags), 3)
        self.assertEqual(analysis.confidence, 88)

    def test_fills_missing_optional_lists(self):
        raw_payload = {
            "title_suggestion": "تدريب تقني للشباب",
            "summary": "تدريب عملي يساعد الشباب على تطوير مهاراتهم التقنية.",
            "opportunity_type": "training",
            "tags": [],
            "target_audience": [],
            "deadline": None,
            "urgency": None,
            "why_relevant": "يساعد الشباب على بناء خبرة عملية مناسبة لسوق العمل.",
            "confidence": 70,
        }

        normalized = _normalize_analysis_payload(raw_payload, "برنامج تدريب في التكنولوجيا وتحليل البيانات.")
        analysis = OpportunityAnalysis.model_validate(normalized)

        self.assertEqual(analysis.opportunity_type, "تدريب")
        self.assertEqual(analysis.urgency, "غير محددة")
        self.assertGreaterEqual(len(analysis.tags), 3)
        self.assertGreaterEqual(len(analysis.application_steps), 1)
