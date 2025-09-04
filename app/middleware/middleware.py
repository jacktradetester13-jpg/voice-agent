from fastapi import Request, HTTPException
from app.db import setup_business_connection, setup_connection
from ..error_handling import validate_business_id, BusinessError
from app.constants.error_messages import ErrorMessages

async def dispatch(request: Request, call_next):
    try:
        business_id = request.headers.get("Authorization")
        if(business_id):
            validate_business_id(business_id)
        try:
            if(business_id):
                db_conn = await setup_business_connection(business_id)
                request.state.business_id = business_id
            else:
                db_conn = await setup_connection()
            request.state.db = db_conn
        except Exception as e:
            raise BusinessError(
                message=ErrorMessages.DATABASE_CONNECTION_ERROR + " - " + str(e),
                status_code=500
            )
        return await call_next(request)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": ErrorMessages.INTERNAL_SERVER_ERROR + " - " + str(e)
            }
        )