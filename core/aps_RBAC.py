from typing import List
from fastapi import HTTPException, status
from models.aps_user import UserRole, User


class RoleChecker:
    """
    Role-based access control checker
    Ye class check karti hai ke user ki required role hai ya nahi
    """
    
    def __init__(self, allowed_roles: List[UserRole]):
        self.allowed_roles = allowed_roles
    
    def __call__(self, current_user: User):
        """
        Check karta hai ke current user ki role allowed hai ya nahi
        """
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[role.value for role in self.allowed_roles]}"
            )
        return current_user


# Permission presets - Common role combinations

def master_admin_only(current_user: User):
    """Only MASTER_ADMIN can access"""
    if current_user.role != UserRole.MASTER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Master Admin can access this resource"
        )
    return current_user


def authenticated_users(current_user: User):
    """All authenticated users can access"""
    return current_user


def non_demo_users(current_user: User):
    """Demo users ko block karta hai"""
    if current_user.is_demo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo users cannot access this resource"
        )
    return current_user


# Route-specific permissions

ROLE_PERMISSIONS = {
    "MASTER_ADMIN": {
        "can_create_users": True,
        "can_delete_users": True,
        "can_view_all_users": True,
        "can_create_demo_users": True,
        "can_access_all_dashboards": True,
    },
    "INSTITUTIONAL": {
        "can_access_own_dashboard": True,
        "can_view_own_data": True,
    },
    "BROKERAGE": {
        "can_access_own_dashboard": True,
        "can_view_own_data": True,
    },
    "REALTOR": {
        "can_access_own_dashboard": True,
        "can_view_own_data": True,
    },
    "CONSUMER": {
        "can_access_read_only": True,
    },
    "DEMO": {
        "can_access_read_only": True,
        "is_temporary": True,
    }
}


def check_permission(user: User, permission: str) -> bool:
    """
    Check karta hai ke user ko specific permission hai ya nahi
    
    Args:
        user: Current user object
        permission: Permission string (e.g., 'can_create_users')
    
    Returns:
        True if user has permission, False otherwise
    """
    role_perms = ROLE_PERMISSIONS.get(user.role.value, {})
    return role_perms.get(permission, False)