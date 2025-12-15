# from fastapi import FastAPI
# from fastapi import Depends
# from fastapi.middleware.cors import CORSMiddleware
# from aps_config import settings
# from db.aps_database import init_db
# from api import aps_auth, aps_users, aps_demo
# from core.aps_dependencies import get_current_user
# # Import dependency
# from core.aps_dependencies import get_current_user
# from fastapi import Depends
# # Add these imports to your existing aps_main.py
# from api.aps_reports import router as reports_router
# from fastapi.middleware.cors import CORSMiddleware
# from api.aps_auth import router as auth_router
# from api.aps_users import router as users_router
# from api.aps_demo import router as demo_router
# from api.aps_reports import router as reports_router  # NEW
# from db.aps_database import engine, Base


# # FastAPI app instance
# app = FastAPI(
#     title=settings.APP_NAME,
#     description="Role-Based Stateless Authentication System with PostgreSQL",
#     version="1.0.0"
# )

# # CORS middleware - Frontend ke liye
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # Production mein specific origins use karo
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # Database initialization
# @app.on_event("startup")
# def on_startup():
#     """Application startup event - Database tables create karta hai"""
#     init_db()
#     print("✅ Database initialized!")


# # Health check endpoint
# @app.get("/", tags=["Health"])
# def root():
#     """API health check"""
#     return {
#         "status": "online",
#         "app": settings.APP_NAME,
#         "message": "Authentication API is running!"
#     }


# # Include routers
# app.include_router(aps_auth.router)
# app.include_router(aps_users.router)
# app.include_router(aps_demo.router)


# # Role-based dashboard endpoints (examples)
# @app.get("/dashboard/master-admin", tags=["Dashboards"])
# def master_admin_dashboard(current_user = Depends(get_current_user)):
#     """Master Admin Dashboard - Full access"""
#     from core.aps_RBAC import master_admin_only
#     master_admin_only(current_user)
#     return {"message": "Welcome to Master Admin Dashboard", "access": "full"}


# @app.get("/dashboard/institutional", tags=["Dashboards"])
# def institutional_dashboard(current_user = Depends(get_current_user)):
#     """Institutional Dashboard - Limited access"""
#     from core.aps_RBAC import RoleChecker
#     from models.aps_user import UserRole
#     checker = RoleChecker([UserRole.MASTER_ADMIN, UserRole.INSTITUTIONAL])
#     checker(current_user)
#     return {"message": "Welcome to Institutional Dashboard", "access": "limited"}


# @app.get("/dashboard/brokerage", tags=["Dashboards"])
# def brokerage_dashboard(current_user = Depends(get_current_user)):
#     """Brokerage Dashboard"""
#     from core.aps_RBAC import RoleChecker
#     from models.aps_user import UserRole
#     checker = RoleChecker([UserRole.MASTER_ADMIN, UserRole.BROKERAGE])
#     checker(current_user)
#     return {"message": "Welcome to Brokerage Dashboard", "access": "limited"}


# @app.get("/dashboard/realtor", tags=["Dashboards"])
# def realtor_dashboard(current_user = Depends(get_current_user)):
#     """Realtor Dashboard"""
#     from core.aps_RBAC import RoleChecker
#     from models.aps_user import UserRole
#     checker = RoleChecker([UserRole.MASTER_ADMIN, UserRole.REALTOR])
#     checker(current_user)
#     return {"message": "Welcome to Realtor Dashboard", "access": "limited"}


# @app.get("/dashboard/consumer", tags=["Dashboards"])
# def consumer_dashboard(current_user = Depends(get_current_user)):
#     """Consumer Dashboard - Read only"""
#     from core.aps_RBAC import RoleChecker
#     from models.aps_user import UserRole
#     checker = RoleChecker([UserRole.MASTER_ADMIN, UserRole.CONSUMER])
#     checker(current_user)
#     return {"message": "Welcome to Consumer Dashboard", "access": "read-only"}



# # Add this line after your existing router inclusions:
# app.include_router(reports_router)

# # Full example of updated main file structure:

# # Create tables
# Base.metadata.create_all(bind=engine)

# app = FastAPI(
#     title="APS Market Intelligence API",
#     description="Automated Property Solutions - Market Intelligence & Data Analysis",
#     version="1.0.0"
# )

# # CORS
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Include routers
# app.include_router(auth_router)
# app.include_router(users_router)
# app.include_router(demo_router)
# app.include_router(reports_router)  # NEW

# @app.get("/")
# def root():
#     return {
#         "message": "APS Market Intelligence API",
#         "version": "1.0.0",
#         "status": "operational"
#     }

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8080)




from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from aps_config import settings
from db.aps_database import init_db
from core.aps_dependencies import get_current_user

# Routers
from api.aps_auth import router as auth_router
from api.aps_users import router as users_router
from api.aps_demo import router as demo_router
from api.aps_reports import router as reports_router

# Optional: dashboard RBAC imports (used inside routes)
# from core.aps_RBAC import RoleChecker, master_admin_only
# from models.aps_user import UserRole


# ======================================================
# FastAPI App (ONLY ONE INSTANCE)
# ======================================================
app = FastAPI(
    title="APS Market Intelligence API",
    description="Automated Property Solutions – Auth, Scoring & Reports",
    version="1.0.0"
)

# ======================================================
# CORS Middleware
# ======================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # production mein restrict karo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======================================================
# Startup Event
# ======================================================
@app.on_event("startup")
def on_startup():
    init_db()
    print("✅ Database initialized successfully")

# ======================================================
# Health Check
# ======================================================
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "online",
        "app": "APS Market Intelligence API"
    }

# ======================================================
# Routers (WITH PREFIXES)
# ======================================================
# app.include_router(
#     auth_router,
#     prefix="/api/v1/auth",
#     tags=["Auth"]
# )


# app.include_router(
#     users_router,
#     prefix="/api/v1/users",
#     tags=["Users"]
# )

# app.include_router(
#     demo_router,
#     prefix="/api/v1/demo",
#     tags=["Demo"]
# )

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(demo_router)
app.include_router(reports_router)


# 🔥 REPORT UPLOAD & GENERATION (IMPORTANT)
app.include_router(
    reports_router,
    prefix="/api/v1/reports",
    tags=["Reports"]
)

# ======================================================
# Role-Based Dashboards (UNCHANGED LOGIC)
# ======================================================

@app.get("/api/v1/dashboard/master-admin", tags=["Dashboards"])
def master_admin_dashboard(current_user = Depends(get_current_user)):
    from core.aps_RBAC import master_admin_only
    master_admin_only(current_user)
    return {"message": "Welcome to Master Admin Dashboard", "access": "full"}


@app.get("/api/v1/dashboard/institutional", tags=["Dashboards"])
def institutional_dashboard(current_user = Depends(get_current_user)):
    from core.aps_RBAC import RoleChecker
    from models.aps_user import UserRole
    RoleChecker([UserRole.MASTER_ADMIN, UserRole.INSTITUTIONAL])(current_user)
    return {"message": "Welcome to Institutional Dashboard", "access": "limited"}


@app.get("/api/v1/dashboard/brokerage", tags=["Dashboards"])
def brokerage_dashboard(current_user = Depends(get_current_user)):
    from core.aps_RBAC import RoleChecker
    from models.aps_user import UserRole
    RoleChecker([UserRole.MASTER_ADMIN, UserRole.BROKERAGE])(current_user)
    return {"message": "Welcome to Brokerage Dashboard", "access": "limited"}


@app.get("/api/v1/dashboard/realtor", tags=["Dashboards"])
def realtor_dashboard(current_user = Depends(get_current_user)):
    from core.aps_RBAC import RoleChecker
    from models.aps_user import UserRole
    RoleChecker([UserRole.MASTER_ADMIN, UserRole.REALTOR])(current_user)
    return {"message": "Welcome to Realtor Dashboard", "access": "limited"}


@app.get("/api/v1/dashboard/consumer", tags=["Dashboards"])
def consumer_dashboard(current_user = Depends(get_current_user)):
    from core.aps_RBAC import RoleChecker
    from models.aps_user import UserRole
    RoleChecker([UserRole.MASTER_ADMIN, UserRole.CONSUMER])(current_user)
    return {"message": "Welcome to Consumer Dashboard", "access": "read-only"}

# ======================================================
# Local Run
# ======================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("aps_main:app", host="0.0.0.0", port=8000, reload=True)
