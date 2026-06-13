from fastapi import HTTPException, status


class AccrediFlowException(Exception):
    def __init__(self, message: str, error_code: str = "INTERNAL_ERROR"):
        self.message = message
        self.error_code = error_code
        super().__init__(message)


# Auth exceptions
class InvalidCredentialsError(AccrediFlowException):
    def __init__(self):
        super().__init__("Invalid email or password", "INVALID_CREDENTIALS")


class AccountLockedError(AccrediFlowException):
    def __init__(self):
        super().__init__("Account locked due to too many failed attempts", "ACCOUNT_LOCKED")


class TokenExpiredError(AccrediFlowException):
    def __init__(self):
        super().__init__("Token has expired", "TOKEN_EXPIRED")


class InvalidTokenError(AccrediFlowException):
    def __init__(self):
        super().__init__("Invalid or malformed token", "INVALID_TOKEN")


class InsufficientPermissionsError(AccrediFlowException):
    def __init__(self, action: str = ""):
        msg = f"Insufficient permissions{f' to {action}' if action else ''}"
        super().__init__(msg, "INSUFFICIENT_PERMISSIONS")


# Resource exceptions
class NotFoundError(AccrediFlowException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(f"{resource} not found", "NOT_FOUND")


class AlreadyExistsError(AccrediFlowException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(f"{resource} already exists", "ALREADY_EXISTS")


class ValidationError(AccrediFlowException):
    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


# Feedback exceptions
class FeedbackTokenUsedError(AccrediFlowException):
    def __init__(self):
        super().__init__("This feedback link has already been used", "TOKEN_ALREADY_USED")


class FeedbackTokenInvalidError(AccrediFlowException):
    def __init__(self):
        super().__init__("This feedback link is invalid or does not exist", "TOKEN_INVALID")


class FeedbackCampaignClosedError(AccrediFlowException):
    def __init__(self):
        super().__init__("This feedback campaign is no longer active", "CAMPAIGN_CLOSED")


class FeedbackCampaignNotActiveError(AccrediFlowException):
    def __init__(self):
        super().__init__("Feedback campaign is not in active state", "CAMPAIGN_NOT_ACTIVE")


# Integration exceptions
class IntegrationError(AccrediFlowException):
    def __init__(self, module: str, message: str = ""):
        super().__init__(
            f"Integration error with {module} module: {message}",
            "INTEGRATION_ERROR",
        )


# HTTP exception helpers
def http_not_found(resource: str = "Resource") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"error_code": "NOT_FOUND", "message": f"{resource} not found"},
    )


def http_forbidden(action: str = "") -> HTTPException:
    msg = f"Insufficient permissions{f' to {action}' if action else ''}"
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={"error_code": "FORBIDDEN", "message": msg},
    )


def http_bad_request(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail={"error_code": "BAD_REQUEST", "message": message},
    )
