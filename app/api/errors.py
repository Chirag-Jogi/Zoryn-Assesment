import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from jose import JWTError

async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all exception handler to ensure the API 
    always returns a structured JSON error response.
    """
    logging.error(f"⚠️ Unhandled Exception: {str(exc)}", exc_info=True)
    
    # Database Errors
    if isinstance(exc, SQLAlchemyError):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Database integrity error. Check logs for details."}
        )
    
    # JWT Errors
    if isinstance(exc, JWTError):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": "Could not validate credentials."}
        )
    
    # Generic Errors
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected server error occurred. Please contact support."}
    )
