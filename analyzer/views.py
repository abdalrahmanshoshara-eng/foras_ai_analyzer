import json
from pathlib import Path

from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .services.analyzer_service import OpportunityAnalyzerService
from .services.exceptions import (
    AIProviderConfigurationError,
    AIProviderResponseError,
    InvalidOpportunityTextError,
)


def _load_samples() -> list[dict]:
    samples_path = Path(settings.BASE_DIR) / "data" / "sample_opportunities.json"
    if not samples_path.exists():
        return []
    with samples_path.open("r", encoding="utf-8") as file:
        return json.load(file)


@ensure_csrf_cookie
def home(request: HttpRequest):
    return render(
        request,
        "analyzer/index.html",
        {
            "samples": _load_samples(),
            "active_provider": settings.AI_PROVIDER,
        },
    )


@require_POST
def analyze_opportunity(request: HttpRequest) -> JsonResponse:
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse(
            {"ok": False, "error": "صيغة الطلب غير صحيحة. أرسل JSON صالحا."},
            status=400,
        )

    description = payload.get("description", "")

    try:
        analysis = OpportunityAnalyzerService().analyze(description)
    except InvalidOpportunityTextError as exc:
        return JsonResponse({"ok": False, "error": "نص الفرصة غير صالح.", "details": str(exc)}, status=400)
    except AIProviderConfigurationError as exc:
        return JsonResponse({"ok": False, "error": "إعدادات مزود الذكاء الاصطناعي غير مكتملة.", "details": str(exc)}, status=500)
    except AIProviderResponseError as exc:
        return JsonResponse({"ok": False, "error": "تعذر تحليل الفرصة عبر الذكاء الاصطناعي.", "details": str(exc)}, status=502)

    return JsonResponse(
        {
            "ok": True,
            "provider": settings.AI_PROVIDER,
            "analysis": analysis.model_dump(),
        }
    )
