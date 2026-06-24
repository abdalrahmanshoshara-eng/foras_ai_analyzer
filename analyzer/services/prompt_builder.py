from .schemas import OpportunityAnalysis


class OpportunityPromptBuilder:
    """يبني Prompt ثابت وقابل للاختبار حتى تكون استجابة الذكاء الاصطناعي منظمة."""

    @staticmethod
    def build(description: str) -> str:
        schema_fields = ", ".join(OpportunityAnalysis.model_fields.keys())
        return f"""
أنت مساعد تحرير ذكي لمنصة "فرص خضراء"، وهي منصة عربية تنشر المنح والفرص للشباب.

حلل نص الفرصة التالي وأرجع JSON صالحا فقط، بدون Markdown وبدون شرح خارج JSON.
يجب أن يحتوي JSON على هذه المفاتيح فقط:
{schema_fields}

تعليمات مهمة:
- اكتب كل القيم باللغة العربية.
- summary: ملخص عملي من سطرين كحد أقصى.
- opportunity_type: اختر واحدة فقط من: منحة، تدريب، وظيفة، مسابقة، زمالة، تطوع، مؤتمر، أخرى.
- tags: من 3 إلى 8 وسوم مفيدة للبحث.
- target_audience: الفئات المناسبة للفرصة.
- countries: الدول المذكورة صراحة أو الدولة المستنتجة بوضوح، وإلا قائمة فارغة.
- deadline: الموعد النهائي إن وجد، وإلا null.
- urgency: عاجلة إذا الموعد قريب جدا، قريبة إذا خلال شهر تقريبا، متوسطة إذا غير قريب، غير محددة إذا لا يوجد موعد.
- eligibility: أهم شروط الأهلية.
- application_steps: خطوات التقديم المختصرة.
- why_relevant: لماذا هذه الفرصة مناسبة لجمهور فرص خضراء.
- confidence: رقم من 0 إلى 100 يعبر عن ثقتك في الاستخراج.

نص الفرصة:
{description}
""".strip()
