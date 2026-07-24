class AppException(Exception):
    """Base application exception."""

    pass


class ValidationException(AppException):
    """Raised when validation fails."""

    pass


class ConfigurationException(AppException):
    """Raised when configuration is invalid."""

    pass


class DatabaseException(AppException):
    """Raised for database-related errors."""

    pass


class LLMException(AppException):
    """Raised for LLM provider failures."""

    pass


class FHIRException(AppException):
    """Raised for FHIR API errors."""

    pass


class CRMException(AppException):
    """Raised for CRM integration errors."""

    pass


class PipelineException(AppException):
    """Raised when pipeline execution fails."""

    pass


class RecordNotFoundException(AppException):
    """Raised when a record cannot be found."""

    pass


class AuthenticationException(AppException):
    """Raised for authentication failures."""

    pass


class AuthorizationException(AppException):
    """Raised for authorization failures."""

    pass