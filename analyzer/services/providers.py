import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from .exceptions import AIProviderConfigurationError, AIProviderResponseError
from .prompt_builder import OpportunityPromptBuilder
from .schemas import OpportunityAnalysis


class AIProvider(ABC):
    """Interface لعزل التطبيق عن تفاصيل مزود الذكاء الاصطناعي."""

    @abstractmethod
    def analyze(self, description: str) -> OpportunityAnalysis:
        raise NotImplementedError


def _extract_json_object(raw_text: str) -> dict:
    """يتعامل مع الحالات التي يضيف فيها النموذج نصا قبل أو بعد JSON."""
    if not raw_text or not raw_text.strip():
        raise AIProviderResponseError("مزود الذكاء الاصطناعي أعاد استجابة فارغة.")

    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise AIProviderResponseError("استجابة الذكاء الاصطناعي يجب أن تكون JSON Object.")
        return parsed
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise AIProviderResponseError("تعذر العثور على JSON صالح في استجابة الذكاء الاصطناعي.")
        try:
            parsed = json.loads(match.group(0))
            if not isinstance(parsed, dict):
                raise AIProviderResponseError("استجابة الذكاء الاصطناعي يجب أن تكون JSON Object.")
            return parsed
        except json.JSONDecodeError as exc:
            raise AIProviderResponseError("استجابة الذكاء الاصطناعي ليست JSON صالحا.") from exc


def _as_list(value: Any) -> list[str]:
    """يحول أي قيمة واردة من النموذج إلى قائمة نصية نظيفة."""
    if value is None:
        return []
    if isinstance(value, list):
        items = value
    elif isinstance(value, str):
        # Gemini أحيانا يرجع الوسوم كنص مفصول بفواصل بدل List.
        items = re.split(r"[,،;؛\n]+", value)
    else:
        items = [value]

    result: list[str] = []
    for item in items:
        cleaned = str(item).strip()
        if cleaned and cleaned not in result:
            result.append(cleaned)
    return result


def _clean_text(value: Any, default: str) -> str:
    cleaned = str(value or "").strip()
    return cleaned or default


def _normalize_opportunity_type(value: Any, description: str) -> str:
    raw = str(value or "").strip().lower()
    mapping = {
        "scholarship": "منحة",
        "grant": "منحة",
        "fellowship": "زمالة",
        "internship": "تدريب",
        "training": "تدريب",
        "job": "وظيفة",
        "competition": "مسابقة",
        "challenge": "مسابقة",
        "volunteering": "تطوع",
        "volunteer": "تطوع",
        "conference": "مؤتمر",
        "other": "أخرى",
        "منح": "منحة",
        "منحة": "منحة",
        "تدريب": "تدريب",
        "وظيفة": "وظيفة",
        "مسابقة": "مسابقة",
        "زمالة": "زمالة",
        "تطوع": "تطوع",
        "مؤتمر": "مؤتمر",
        "أخرى": "أخرى",
        "اخرى": "أخرى",
    }
    if raw in mapping:
        return mapping[raw]

    text = f"{raw} {description}".lower()
    if any(word in text for word in ["منحة", "scholarship", "دراسة", "ماجستير", "بكالوريوس"]):
        return "منحة"
    if any(word in text for word in ["تدريب", "internship", "training"]):
        return "تدريب"
    if any(word in text for word in ["وظيفة", "job", "hiring"]):
        return "وظيفة"
    if any(word in text for word in ["زمالة", "fellowship"]):
        return "زمالة"
    if any(word in text for word in ["مسابقة", "competition", "challenge"]):
        return "مسابقة"
    if any(word in text for word in ["تطوع", "volunteer"]):
        return "تطوع"
    if any(word in text for word in ["مؤتمر", "conference", "summit"]):
        return "مؤتمر"
    return "أخرى"


def _normalize_urgency(value: Any, deadline: str | None) -> str:
    raw = str(value or "").strip().lower()
    if raw in {"عاجلة", "urgent", "high"}:
        return "عاجلة"
    if raw in {"قريبة", "soon", "near"}:
        return "قريبة"
    if raw in {"متوسطة", "medium", "normal"}:
        return "متوسطة"
    if raw in {"غير محددة", "غير محدد", "unknown", "not specified", "none"}:
        return "غير محددة"
    return "قريبة" if deadline else "غير محددة"


def _extract_simple_deadline(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned or cleaned.lower() in {"null", "none", "غير محدد", "غير محددة", "لا يوجد"}:
            return None
        return cleaned[:40]
    return str(value).strip()[:40] or None


def _fallback_tags(description: str, opportunity_type: str) -> list[str]:
    text = description.lower()
    tags = [opportunity_type]
    keyword_tags = {
        "الطاقة المتجددة": ["طاقة", "renewable", "استدامة", "sustainability"],
        "الذكاء الاصطناعي": ["ذكاء", "ai", "machine learning"],
        "التكنولوجيا": ["تقنية", "تكنولوجيا", "برمجة", "software", "web"],
        "ريادة الأعمال": ["ريادة", "startup", "entrepreneur"],
        "المناخ": ["مناخ", "climate"],
        "الطلاب": ["طلاب", "student"],
    }
    for tag, aliases in keyword_tags.items():
        if any(alias in text for alias in aliases):
            tags.append(tag)
    while len(tags) < 3:
        tags.append("فرصة للشباب")
    return tags[:8]


def _normalize_analysis_payload(data: dict, description: str) -> dict:
    """
    Gemini قد يرجع JSON صحيحا لكنه غير مطابق 100% للـ Pydantic Schema
    مثل English labels، مفاتيح إضافية، أو قائمة مكتوبة كنص.
    هذه الطبقة تجعل الاستجابة مرنة بدون التضحية بجودة الـ Schema النهائي.
    """
    allowed_keys = set(OpportunityAnalysis.model_fields.keys())
    normalized = {key: data.get(key) for key in allowed_keys}

    deadline = _extract_simple_deadline(normalized.get("deadline"))
    opportunity_type = _normalize_opportunity_type(normalized.get("opportunity_type"), description)

    tags = _as_list(normalized.get("tags"))
    if len(tags) < 3:
        for tag in _fallback_tags(description, opportunity_type):
            if tag not in tags:
                tags.append(tag)
    tags = tags[:8]

    target_audience = _as_list(normalized.get("target_audience"))[:5]
    if not target_audience:
        target_audience = ["الشباب المهتمون بتطوير مهاراتهم"]

    eligibility = _as_list(normalized.get("eligibility"))[:6]
    if not eligibility:
        eligibility = ["استيفاء شروط الجهة المعلنة", "تقديم المستندات المطلوبة في الموعد المحدد"]

    application_steps = _as_list(normalized.get("application_steps"))[:6]
    if not application_steps:
        application_steps = ["قراءة تفاصيل الفرصة", "تجهيز المستندات المطلوبة", "التقديم عبر الرابط الرسمي"]

    countries = _as_list(normalized.get("countries"))[:8]

    confidence_raw = normalized.get("confidence", 75)
    try:
        confidence = int(float(str(confidence_raw).replace("%", "").strip()))
    except (TypeError, ValueError):
        confidence = 75
    confidence = max(0, min(100, confidence))

    summary = _clean_text(
        normalized.get("summary"),
        "فرصة مناسبة للشباب المهتمين بتطوير مهاراتهم والوصول إلى فرص تعليمية أو مهنية ذات أثر.",
    )
    if len(summary) < 20:
        summary = f"{summary} فرصة مناسبة لجمهور فرص خضراء."

    title = _clean_text(normalized.get("title_suggestion"), f"{opportunity_type} مناسبة لجمهور فرص خضراء")
    if len(title) < 5:
        title = f"{opportunity_type} جديدة لجمهور فرص خضراء"

    why_relevant = _clean_text(
        normalized.get("why_relevant"),
        "تضيف هذه الفرصة قيمة لجمهور فرص خضراء لأنها تساعد الشباب على الوصول إلى فرصة تعليمية أو مهنية مناسبة.",
    )
    if len(why_relevant) < 20:
        why_relevant = "تساعد هذه الفرصة الشباب على تطوير مهاراتهم والوصول إلى مسار أفضل."

    return {
        "title_suggestion": title[:140],
        "summary": summary[:500],
        "opportunity_type": opportunity_type,
        "tags": tags,
        "target_audience": target_audience,
        "countries": countries,
        "deadline": deadline,
        "urgency": _normalize_urgency(normalized.get("urgency"), deadline),
        "eligibility": eligibility,
        "application_steps": application_steps,
        "why_relevant": why_relevant[:500],
        "confidence": confidence,
    }


@dataclass(frozen=True)
class MockAIProvider(AIProvider):
    """
    مزود محلي deterministic للاختبار والتجربة دون API Key.
    لا يغني عن المزود الحقيقي، لكنه يجعل المشروع يعمل فوريا ويضمن نجاح الاختبارات.
    """

    def analyze(self, description: str) -> OpportunityAnalysis:
        lower_text = description.lower()
        opportunity_type = self._detect_type(lower_text)
        countries = self._detect_countries(description)
        deadline = self._detect_deadline(description)
        tags = self._build_tags(lower_text, opportunity_type, countries)

        result = {
            "title_suggestion": self._build_title(opportunity_type, tags, countries),
            "summary": self._build_summary(description, opportunity_type),
            "opportunity_type": opportunity_type,
            "tags": tags,
            "target_audience": self._detect_audience(lower_text),
            "countries": countries,
            "deadline": deadline,
            "urgency": "قريبة" if deadline else "غير محددة",
            "eligibility": self._detect_eligibility(description),
            "application_steps": [
                "قراءة شروط الفرصة بعناية",
                "تجهيز المستندات المطلوبة",
                "تعبئة نموذج التقديم الرسمي",
            ],
            "why_relevant": "هذه الفرصة مناسبة لجمهور فرص خضراء لأنها تساعد الشباب على الوصول إلى تعليم أو تدريب أو تجربة مهنية ذات أثر.",
            "confidence": 78,
        }
        return OpportunityAnalysis.model_validate(result)

    @staticmethod
    def _detect_type(text: str) -> str:
        if any(word in text for word in ["منحة", "scholarship", "دراسة", "ماجستير", "بكالوريوس"]):
            return "منحة"
        if any(word in text for word in ["تدريب", "internship", "برنامج تدريبي"]):
            return "تدريب"
        if any(word in text for word in ["وظيفة", "job", "hiring", "توظيف"]):
            return "وظيفة"
        if any(word in text for word in ["مسابقة", "competition", "challenge"]):
            return "مسابقة"
        if any(word in text for word in ["زمالة", "fellowship"]):
            return "زمالة"
        if any(word in text for word in ["تطوع", "volunteer"]):
            return "تطوع"
        if any(word in text for word in ["مؤتمر", "conference", "summit"]):
            return "مؤتمر"
        return "أخرى"

    @staticmethod
    def _detect_countries(text: str) -> list[str]:
        countries_map = {
            "مصر": ["مصر", "egypt"],
            "السعودية": ["السعودية", "saudi", "riyadh", "jeddah"],
            "الإمارات": ["الإمارات", "uae", "dubai", "abu dhabi"],
            "ألمانيا": ["ألمانيا", "germany", "berlin"],
            "هولندا": ["هولندا", "netherlands"],
            "فرنسا": ["فرنسا", "france"],
            "أوروبا": ["أوروبا", "europe"],
            "الولايات المتحدة": ["الولايات المتحدة", "usa", "united states"],
            "المملكة المتحدة": ["المملكة المتحدة", "uk", "britain", "london"],
        }
        lower_text = text.lower()
        return [country for country, aliases in countries_map.items() if any(alias in lower_text for alias in aliases)]

    @staticmethod
    def _detect_deadline(text: str) -> str | None:
        patterns = [
            r"(?:الموعد النهائي|آخر موعد|deadline)\s*[:：]?\s*([^\.\n،,]+)",
            r"(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})",
            r"(\d{4}[/\-]\d{1,2}[/\-]\d{1,2})",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None

    @staticmethod
    def _build_tags(text: str, opportunity_type: str, countries: list[str]) -> list[str]:
        tags = [opportunity_type]
        keyword_tags = {
            "الذكاء الاصطناعي": ["ai", "ذكاء اصطناعي", "machine learning"],
            "الطاقة المتجددة": ["طاقة", "renewable", "sustainability", "استدامة"],
            "ريادة الأعمال": ["startup", "entrepreneur", "ريادة"],
            "الصحة": ["health", "صحة", "medical"],
            "التكنولوجيا": ["technology", "tech", "برمجة", "software"],
            "البيئة": ["environment", "green", "climate", "مناخ"],
            "الطلاب": ["student", "طلاب", "خريجين"],
        }
        for tag, aliases in keyword_tags.items():
            if any(alias in text for alias in aliases):
                tags.append(tag)
        tags.extend(countries[:2])
        while len(tags) < 3:
            tags.append("فرصة للشباب")
        return tags[:8]

    @staticmethod
    def _detect_audience(text: str) -> list[str]:
        audience = []
        if any(word in text for word in ["طلاب", "student", "undergraduate"]):
            audience.append("الطلاب")
        if any(word in text for word in ["خريج", "graduate"]):
            audience.append("الخريجون")
        if any(word in text for word in ["باحث", "researcher"]):
            audience.append("الباحثون")
        if not audience:
            audience.append("الشباب المهتمون بتطوير مهاراتهم")
        return audience[:5]

    @staticmethod
    def _detect_eligibility(text: str) -> list[str]:
        if any(word in text.lower() for word in ["english", "إنجليزية", "انجليزي"]):
            return ["إجادة اللغة الإنجليزية", "استيفاء شروط الجهة المانحة"]
        return ["استيفاء شروط الجهة المانحة", "تقديم المستندات المطلوبة في الموعد المحدد"]

    @staticmethod
    def _build_title(opportunity_type: str, tags: list[str], countries: list[str]) -> str:
        topic = next((tag for tag in tags if tag != opportunity_type), "تطوير المهارات")
        location = f" في {countries[0]}" if countries else ""
        return f"{opportunity_type} في مجال {topic}{location}"

    @staticmethod
    def _build_summary(description: str, opportunity_type: str) -> str:
        snippet = description.strip().replace("\n", " ")
        if len(snippet) > 210:
            snippet = snippet[:207].rstrip() + "..."
        return f"هذه {opportunity_type} تستهدف الشباب المهتمين بتطوير مهاراتهم. {snippet}"


@dataclass(frozen=True)
class GeminiAIProvider(AIProvider):
    api_key: str
    model: str

    def __post_init__(self) -> None:
        if not self.api_key:
            raise AIProviderConfigurationError("GEMINI_API_KEY غير موجود. أضفه في ملف .env أو استخدم AI_PROVIDER=mock.")

    def analyze(self, description: str) -> OpportunityAnalysis:
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise AIProviderConfigurationError("حزمة google-genai غير مثبتة.") from exc

        prompt = OpportunityPromptBuilder.build(description)
        try:
            client = genai.Client(api_key=self.api_key)
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    response_mime_type="application/json",
                    # هذه أهم إضافة: تجبر Gemini أن يرجع نفس هيكل Pydantic بدل JSON حر.
                    response_schema=OpportunityAnalysis,
                ),
            )
        except Exception as exc:
            raise AIProviderResponseError(f"فشل الاتصال بمزود Gemini: {exc}") from exc

        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, OpportunityAnalysis):
            return parsed
        if isinstance(parsed, dict):
            data = parsed
        else:
            data = _extract_json_object(getattr(response, "text", "") or "")

        normalized = _normalize_analysis_payload(data, description)
        try:
            return OpportunityAnalysis.model_validate(normalized)
        except ValidationError as exc:
            # رسالة تفصيلية للمطور بدل رسالة عامة يصعب إصلاحها.
            errors = json.dumps(exc.errors(), ensure_ascii=False, indent=2)
            raise AIProviderResponseError(f"JSON المستلم من Gemini لا يطابق مخطط التحليل المطلوب بعد التطبيع. التفاصيل: {errors}") from exc
