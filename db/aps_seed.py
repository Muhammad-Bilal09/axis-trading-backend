from sqlalchemy.orm import Session
from models.aps_user import User, UserRole
from core.aps_security import get_password_hash
from db.aps_database import SessionLocal


def create_master_admin():
    """
    Master Admin account manually create karta hai
    Ye function sirf ek baar chalana hai - initial setup ke time
    
    Master Admin Details:
    - Email: admin@axistrademarket.ai
    - Password: Temp123!
    - Role: MASTER_ADMIN
    - Full Access to all routes
    """
    db = SessionLocal()
    
    try:
        # Check if master admin already exists
        existing_admin = db.query(User).filter(
            User.email == "admin@axistrademarket.ai"
        ).first()
        
        if existing_admin:
            print("✅ Master Admin already exists!")
            return
        
        # Create master admin
        master_admin = User(
            email="admin@axistrademarket.ai",
            hashed_password=get_password_hash("Temp123!"),
            full_name="Master Administrator",
            role=UserRole.MASTER_ADMIN,
            is_active=True,
            is_verified=True,
            is_demo=False
        )
        
        db.add(master_admin)
        db.commit()
        db.refresh(master_admin)
        
        print("✅ Master Admin created successfully!")
        print(f"   Email: {master_admin.email}")
        print(f"   Password: Temp123!")
        print(f"   Role: {master_admin.role.value}")
        print("\n⚠️  IMPORTANT: Please change the password after first login!")
        
    except Exception as e:
        print(f"❌ Error creating Master Admin: {e}")
        db.rollback()
    finally:
        db.close()


def seed_sample_users():
    """
    Sample users create karta hai (testing ke liye)
    Production mein ye function use mat karna
    """
    db = SessionLocal()
    
    try:
        sample_users = [
            {
                "email": "institutional@example.com",
                "password": "Test123!",
                "full_name": "Institutional User",
                "role": UserRole.INSTITUTIONAL
            },
            {
                "email": "broker@example.com",
                "password": "Test123!",
                "full_name": "Brokerage User",
                "role": UserRole.BROKERAGE
            },
            {
                "email": "realtor@example.com",
                "password": "Test123!",
                "full_name": "Realtor User",
                "role": UserRole.REALTOR
            },
            {
                "email": "consumer@example.com",
                "password": "Test123!",
                "full_name": "Consumer User",
                "role": UserRole.CONSUMER
            }
        ]
        
        for user_data in sample_users:
            existing = db.query(User).filter(
                User.email == user_data["email"]
            ).first()
            
            if not existing:
                user = User(
                    email=user_data["email"],
                    hashed_password=get_password_hash(user_data["password"]),
                    full_name=user_data["full_name"],
                    role=user_data["role"],
                    is_active=True,
                    is_verified=True
                )
                db.add(user)
        
        db.commit()
        print("✅ Sample users created successfully!")
        
    except Exception as e:
        print(f"❌ Error creating sample users: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("🌱 Seeding database...")
    create_master_admin()
    # Uncomment next line for sample users (development only)
    # seed_sample_users()
    print("✅ Database seeding completed!")