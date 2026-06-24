from pydantic import ValidationError

from .exceptions import InvalidOpportunityTextError
from .factory import get_ai_provider
from .schemas import AnalysisInput, OpportunityAnalysis


class OpportunityAnalyzerService:
    """Use Case رئيسي: يستقبل وصف الفرصة ويرجع تحليلا منظما."""

    def analyze(self, description: str) -> OpportunityAnalysis:
        try:
            payload = AnalysisInput(description=description)
        except ValidationError as exc:
            raise InvalidOpportunityTextError(str(exc)) from exc

        provider = get_ai_provider()
        return provider.analyze(payload.description)
