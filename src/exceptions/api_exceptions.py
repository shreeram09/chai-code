"""
Centralized error handling middleware and exception definitions
"""
import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError

logger = logging.getLogger(__name__)

class APIException(Exception):
    """Base exception for API errors"""
    def __init__(self, message: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR, error_code: str = "INTERNAL_ERROR"):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)

class ResourceNotFoundError(APIException):
    """Exception raised when a resource is not found"""
    def __init__(self, resource: str, resource_id: any = None):
        message = f"{resource} not found"
        if resource_id:
            message = f"{resource} with id {resource_id} not found"
        super().__init__(message, status.HTTP_404_NOT_FOUND, f"{resource.upper()}_NOT_FOUND")

class ResourceAlreadyExistsError(APIException):
    """Exception raised when trying to create a duplicate resource"""
    def __init__(self, resource: str, resource_id: any = None):
        message = f"{resource} already exists"
        if resource_id:
            message = f"{resource} with id {resource_id} already exists"
        super().__init__(message, status.HTTP_400_BAD_REQUEST, f"{resource.upper()}_ALREADY_EXISTS")

class ValidationFailedError(APIException):
    """Exception raised when validation fails"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status.HTTP_422_UNPROCESSABLE_ENTITY, "VALIDATION_FAILED")
        self.details = details or {}

class InternalServerError(APIException):
    """Exception raised for internal server errors"""
    def __init__(self, message: str = "Internal server error"):
        super().__init__(message, status.HTTP_500_INTERNAL_SERVER_ERROR, "INTERNAL_SERVER_ERROR")

def create_error_response(error_code: str, message: str, status_code: int, details: dict = None) -> dict:
    """Create a standardized error response"""
    response = {
        "status": "error",
        "error": {
            "code": error_code,
            "message": message,
        }
    }
    if details:
        response["error"]["details"] = details
    return response

async def api_exception_handler(request: Request, exc: APIException) -> JSONResponse:
    """Handle custom API exceptions"""
    logger.error(f"API Exception: {exc.error_code} - {exc.message}")
    
    error_response = create_error_response(
        error_code=exc.error_code,
        message=exc.message,
        status_code=exc.status_code
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def validation_exception_handler(request: Request, exc: ValidationError) -> JSONResponse:
    """Handle Pydantic validation errors"""
    logger.error(f"Validation Error: {exc}")
    
    # Extract validation details
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    error_response = create_error_response(
        error_code="VALIDATION_FAILED",
        message="Request validation failed",
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        details={"validation_errors": errors}
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response
    )

async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions"""
    logger.exception(f"Unexpected error: {str(exc)}")
    
    error_response = create_error_response(
        error_code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response
    )
