from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


OpportunityType = Literal[
    "منحة",
    "تدريب",
    "وظيفة",
    "مسابقة",
    "زمالة",
    "تطوع",
    "مؤتمر",
    "أخرى",
]

UrgencyLevel = Literal["عاجلة", "قريبة", "متوسطة", "غير محددة"]


class AnalysisInput(BaseModel):
    description: str = Field(min_length=40, max_length=5000)

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        cleaned = " ".join(value.strip().split())
        if len(cleaned) < 40:
            raise ValueError("نص الفرصة قصير جدا. أضف وصفا أوضح لا يقل عن 40 حرفا.")
        return cleaned


class OpportunityAnalysis(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title_suggestion: str = Field(min_length=5, max_length=140)
    summary: str = Field(min_length=20, max_length=500)
    opportunity_type: OpportunityType
    tags: list[str] = Field(min_length=3, max_length=8)
    target_audience: list[str] = Field(min_length=1, max_length=5)
    countries: list[str] = Field(default_factory=list, max_length=8)
    deadline: str | None = Field(default=None, max_length=40)
    urgency: UrgencyLevel
    eligibility: list[str] = Field(default_factory=list, max_length=6)
    application_steps: list[str] = Field(default_factory=list, max_length=6)
    why_relevant: str = Field(min_length=20, max_length=500)
    confidence: int = Field(ge=0, le=100)

    @field_validator(
        "tags",
        "target_audience",
        "countries",
        "eligibility",
        "application_steps",
        mode="after",
    )
    @classmethod
    def normalize_list_items(cls, value: list[str]) -> list[str]:
        result: list[str] = []
        for item in value:
            cleaned = str(item).strip()
            if cleaned and cleaned not in result:
                result.append(cleaned)
        return result
