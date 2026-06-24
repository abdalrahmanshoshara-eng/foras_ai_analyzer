from django.conf import settings

from .exceptions import AIProviderConfigurationError
from .providers import AIProvider, GeminiAIProvider, MockAIProvider


def get_ai_provider() -> AIProvider:
    provider_name = settings.AI_PROVIDER

    if provider_name == "mock":
        return MockAIProvider()

    if provider_name == "gemini":
        return GeminiAIProvider(
            api_key=settings.GEMINI_API_KEY,
            model=settings.GEMINI_MODEL,
        )

    raise AIProviderConfigurationError(
        f"AI_PROVIDER غير مدعوم: {provider_name}. القيم المدعومة: mock أو gemini."
    )
