from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.user import TokenData

# Two ways to authorize: 
# 1. Standard OAuth2 form (User/Pass)
reusable_oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")
# 2. Simple 'Paste Token' box for manual testing
http_bearer = HTTPBearer()

async def get_token_from_header(
    token_oauth2: str = Depends(reusable_oauth2),
) -> str:
    """Helper to handle both ways of getting the token."""
    return token_oauth2

async def get_current_user(
    db: AsyncSession = Depends(get_db), 
    token: str = Depends(reusable_oauth2), 
    token_bearer: HTTPAuthorizationCredentials = Depends(http_bearer)
) -> User:
    """
    Get current logged in user.
    Checks BOTH the OAuth2 form AND the 'Paste' HTTP Bearer box.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Use whichever token is provided
    actual_token = token
    if token_bearer:
        actual_token = token_bearer.credentials
    if not actual_token:
        raise credentials_exception

    try:
        payload = jwt.decode(
            actual_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception
    
    # Database call must be awaited now
    from sqlalchemy import select
    query = select(User).where(User.email == token_data.email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user

def check_role(allowed_roles: list[UserRole]):
    """ Middleware-style dependency to check user roles. """
    async def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have enough permissions to perform this action."
            )
        return current_user
    return role_checker
