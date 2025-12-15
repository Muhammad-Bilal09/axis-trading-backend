from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from db.aps_database import get_db
from models.aps_user import User
from core.aps_security import decode_access_token

# HTTP Bearer token scheme
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    JWT token se current user ko fetch karta hai
    
    Steps:
    1. Token ko decode karta hai
    2. Database se user ko fetch karta hai
    3. User active hai ya nahi check karta hai
    4. Demo user expired hai ya nahi check karta hai
    
    Returns:
        User object
    
    Raises:
        HTTPException: Invalid token, user not found, user inactive, or demo expired
    """
    token = credentials.credentials
    
    # Decode token
    token_data = decode_access_token(token)
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Fetch user from database
    user = db.query(User).filter(User.id == token_data.user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Check if demo user is expired
    if user.is_demo and user.is_demo_expired():
        # Auto-disable expired demo user
        user.is_active = False
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo access has expired"
        )
    
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Active user ko return karta hai
    (Already checked in get_current_user, but kept for clarity)
    """
    return current_user