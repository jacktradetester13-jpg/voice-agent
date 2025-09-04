class ErrorMessages:
    # General errors
    INVALID_REQUEST_DATA = "Invalid request data"
    INTERNAL_SERVER_ERROR = "An unexpected error occurred"
    PAYLOAD_REQUIRED = "Payload is required"
    UPDATE_DATA_REQUIRED = "Update data is required"
    
    # Resource errors
    THREAD_NOT_FOUND = "Thread not found"
    CONVERSATION_NOT_FOUND = "Conversation not found"
    INVALID_ID_FORMAT = "Invalid ID format"
    
    # Business errors
    BUSINESS_ID_REQUIRED = "Business ID is required in Authorization header"
    BUSINESS_NOT_FOUND = "Business not found"
    BUSINESS_ACCESS_DENIED = "Access denied to this resource"
    BUSINESS_INVALID_FORMAT = "Invalid business ID format"
    
    # Database errors
    DATABASE_CONNECTION_ERROR = "Failed to connect to database"
    DATABASE_OPERATION_ERROR = "Database operation failed"
    
    # Validation errors
    VALIDATION_ERROR = "Validation error"
    REQUIRED_FIELD_MISSING = "Required field is missing"
    INVALID_FIELD_VALUE = "Invalid field value"
    
    # Authentication/Authorization errors
    UNAUTHORIZED = "Unauthorized access"
    FORBIDDEN = "Access forbidden"
    
    # Rate limiting
    RATE_LIMIT_EXCEEDED = "Rate limit exceeded"
    
    # Resource state errors
    RESOURCE_ALREADY_EXISTS = "Resource already exists"
    RESOURCE_IN_USE = "Resource is currently in use"
    RESOURCE_EXPIRED = "Resource has expired"