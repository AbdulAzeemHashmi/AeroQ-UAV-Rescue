"""Domain exceptions for AeroQ."""


class AeroQError(Exception):
    """Base exception for AeroQ domain errors."""


class ResourceNotFoundError(AeroQError):
    """Raised when a requested database or simulation resource does not exist."""


class ValidationError(AeroQError):
    """Raised when domain validation fails."""


class QuantumExecutionError(AeroQError):
    """Raised when QAOA or quantum circuit simulation fails."""


class ModelNotReadyError(AeroQError):
    """Raised when an AI model checkpoint is missing or invalid."""
