from django.test import SimpleTestCase
from pydantic import ValidationError

from analyzer.services.schemas import AnalysisInput, OpportunityAnalysis


class AnalysisInputTests(SimpleTestCase):
    def test_normalizes_description_spaces(self):
        payload = AnalysisInput(description="  هذه فرصة تدريب مناسبة للطلاب والخريجين في مجال التقنية وتحليل البيانات.  ")
        self.assertNotIn("  ", payload.description)

    def test_rejects_short_description(self):
        with self.assertRaises(ValidationError):
            AnalysisInput(description="قصير جدا")


class OpportunityAnalysisSchemaTests(SimpleTestCase):
    def test_accepts_valid_structured_analysis(self):
        analysis = OpportunityAnalysis.model_validate(
            {
                "title_suggestion": "منحة في مجال الطاقة المتجددة",
                "summary": "فرصة تعليمية مناسبة للطلاب المهتمين بالطاقة والاستدامة.",
                "opportunity_type": "منحة",
                "tags": ["منحة", "الطاقة المتجددة", "أوروبا"],
                "target_audience": ["الطلاب"],
                "countries": ["أوروبا"],
                "deadline": "15-03-2026",
                "urgency": "قريبة",
                "eligibility": ["إجادة اللغة الإنجليزية"],
                "application_steps": ["تجهيز المستندات", "تعبئة النموذج"],
                "why_relevant": "تساعد الشباب على الوصول إلى فرصة تعليمية في مجال مستقبلي.",
                "confidence": 92,
            }
        )

        self.assertEqual(analysis.opportunity_type, "منحة")
        self.assertEqual(analysis.confidence, 92)
