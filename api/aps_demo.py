from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import secrets
import string
from db.aps_database import get_db
from models.aps_user import User, UserRole
from schemas.aps_auth import DemoUserRequest, DemoUserResponse
from core.aps_security import get_password_hash
from core.aps_dependencies import get_current_user
from core.aps_RBAC import master_admin_only
from aps_config import settings

router = APIRouter(prefix="/demo", tags=["Demo Users"])


def generate_random_password(length: int = 12) -> str:
    """
    Random password generate karta hai
    """
    characters = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(secrets.choice(characters) for _ in range(length))


def generate_demo_email() -> str:
    """
    Unique demo email generate karta hai
    Format: demo_TIMESTAMP@axistrademarket.ai
    """
    timestamp = int(datetime.now(timezone.utc).timestamp())
    return f"demo_{timestamp}@axistrademarket.ai"


@router.post("/create", response_model=DemoUserResponse)
def create_demo_user(
    demo_data: DemoUserRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Demo user create karta hai
    
    Restrictions:
    - Sirf MASTER_ADMIN hi demo user create kar sakta hai
    - Demo user 5 din baad automatically expire ho jata hai
    - Demo user read-only access rakhta hai
    
    Returns:
        Email, plain password, and expiry date
    """
    # Only Master Admin can create demo users
    master_admin_only(current_user)
    
    # Generate credentials
    demo_email = generate_demo_email()
    demo_password = generate_random_password()
    
    # Calculate expiry date (5 days from now)
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.DEMO_USER_EXPIRY_DAYS
    )
    
    # Create demo user
    demo_user = User(
        email=demo_email,
        hashed_password=get_password_hash(demo_password),
        full_name=demo_data.full_name or "Demo User",
        role=demo_data.role,
        is_active=True,
        is_verified=False,
        is_demo=True,
        demo_expires_at=expires_at
    )
    
    db.add(demo_user)
    db.commit()
    db.refresh(demo_user)
    
    return {
        "email": demo_email,
        "password": demo_password,  # Plain password sirf is response mein
        "role": demo_data.role.value,
        "expires_at": expires_at.isoformat(),
        "message": f"Demo user created. Access expires in {settings.DEMO_USER_EXPIRY_DAYS} days."
    }

# @router.post("/create", response_model=DemoUserResponse)
# def create_demo_user(
#     demo_data: DemoUserRequest,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_user)
# ):
#     """
#     Demo user create karta hai.
    
#     - Sirf MASTER_ADMIN create kar sakta hai
#     - Demo user 5 din baad expire ho jata hai
#     - Response mein email, password, aur role milega
#     """
#     # Only Master Admin
#     master_admin_only(current_user)
    
#     # Generate unique credentials
#     demo_email = generate_demo_email()
#     demo_password = generate_random_password()
    
#     # Expiry date
#     expires_at = datetime.now(timezone.utc) + timedelta(
#         days=settings.DEMO_USER_EXPIRY_DAYS
#     )
    
#     # Create demo user
#     demo_user = User(
#         email=demo_email,
#         hashed_password=get_password_hash(demo_password),
#         full_name=demo_data.full_name or "Demo User",
#         role=demo_data.role,
#         is_active=True,
#         is_verified=False,
#         is_demo=True,
#         demo_expires_at=expires_at
#     )
    
#     db.add(demo_user)
#     db.commit()
#     db.refresh(demo_user)
    
#     # Return email, password, role
#     return {
#         "email": demo_email,
#         "password": demo_password,  # Plain password sirf response mein
#         "role": demo_user.role.value,
#         "expires_at": expires_at.isoformat(),
#         "message": f"Demo user created. Access expires in {settings.DEMO_USER_EXPIRY_DAYS} days."
#     }


@router.get("/list")
def list_demo_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    All demo users ki list
    Only Master Admin can access
    """
    master_admin_only(current_user)
    
    demo_users = db.query(User).filter(User.is_demo == True).all()
    
    return {
        "total": len(demo_users),
        "users": [
            {
                "id": user.id,
                "email": user.email,
                "role": user.role.value,
                "is_active": user.is_active,
                "expires_at": user.demo_expires_at.isoformat() if user.demo_expires_at else None,
                "is_expired": user.is_demo_expired(),
                "created_at": user.created_at.isoformat()
            }
            for user in demo_users
        ]
    }


@router.delete("/cleanup")
def cleanup_expired_demos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Expired demo users ko deactivate karta hai
    Only Master Admin can access
    """
    master_admin_only(current_user)
    
    # Find all expired demo users
    now = datetime.now(timezone.utc)
    expired_users = db.query(User).filter(
        User.is_demo == True,
        User.is_active == True,
        User.demo_expires_at < now
    ).all()
    
    # Deactivate them
    deactivated_count = 0
    for user in expired_users:
        user.is_active = False
        deactivated_count += 1
    
    db.commit()
    
    return {
        "message": f"Deactivated {deactivated_count} expired demo users",
        "count": deactivated_count
    }