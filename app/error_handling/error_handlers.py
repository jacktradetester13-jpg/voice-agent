from fastapi import HTTPException, status
from bson import ObjectId
from typing import Any, Callable, Awaitable, Dict, List
from ..constants import ErrorMessages

class BusinessError(Exception):
    """Base exception for business-related errors"""
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class UserInputError(BusinessError):
    """user input validation"""
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST
        )

class ResourceNotFoundError(BusinessError):
    """Exception for when a requested resource is not found"""
    def __init__(self, resource_type: str):
        super().__init__(
            message=f"{resource_type} not found",
            status_code=status.HTTP_404_NOT_FOUND
        )

class ValidationError(BusinessError):
    """Exception for validation errors"""
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST
        )

class DatabaseError(BusinessError):
    """Exception for database-related errors"""
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

async def handle_service_errors(func: Callable[..., Awaitable[Any]]) -> Any:
    """Generic error handler for service functions"""
    try:
        return await func
    except UserInputError as e:
        raise HTTPException(
            status_code=e.status_code,
            detail={
                "error": e.message
            }
        )
    except BusinessError as e:
        raise HTTPException(
            status_code=e.status_code,
            detail={
                "error": e.message
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": ErrorMessages.INTERNAL_SERVER_ERROR + " - " + str(e)
            }
        )

def validate_object_id(id_value: str) -> None:
    """Validate if the given string is a valid ObjectId"""
    try:
        ObjectId(id_value)
    except Exception:
        raise UserInputError(
            message=ErrorMessages.INVALID_ID_FORMAT
        )

def validate_business_id(business_id: str) -> None:
    """Validate business ID"""
    if not business_id:
        raise UserInputError(
            message=ErrorMessages.BUSINESS_ID_REQUIRED
        )

def validate_user_input(data: Dict[str, Any], required_fields: List[str]) -> None:
    """Validate user input data against required fields"""
    errors = []
    for field in required_fields:
        if field not in data or data[field] is None or data[field] == "":
            errors.append({
                "field": field,
                "message": f"{field} is required",
                "code": "required_field_missing"
            })
    
    if errors:
        raise UserInputError(
            message=ErrorMessages.VALIDATION_ERROR + str(errors),
        )