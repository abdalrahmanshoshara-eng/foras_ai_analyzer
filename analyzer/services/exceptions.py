class AnalyzerError(Exception):
    """Base class for analyzer domain errors."""


class InvalidOpportunityTextError(AnalyzerError):
    """Raised when user input is invalid."""


class AIProviderConfigurationError(AnalyzerError):
    """Raised when the selected AI provider is not configured correctly."""


class AIProviderResponseError(AnalyzerError):
    """Raised when the AI provider returns malformed or unusable output."""
