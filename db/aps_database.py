# from sqlalchemy import create_engine
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker
# from aps_config import settings

# # Database engine
# engine = create_engine(
#     settings.DATABASE_URL,
#     pool_pre_ping=True,
#     echo=settings.DEBUG
# )

# # Session maker
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# # Base class for models
# Base = declarative_base()


# def get_db():
#     """
#     Database dependency
#     Har request ke liye naya session create hota hai
#     """
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# def init_db():
#     """
#     Initialize database - Create all tables
#     """
#     Base.metadata.create_all(bind=engine)



from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from aps_config import settings


def build_database_url() -> str:
    # Agar DATABASE_URL directly set hai (production / cloud)
    if settings.DATABASE_URL:
        return settings.DATABASE_URL

    # Docker + Local (env-based)
    return (
        f"postgresql+psycopg2://{settings.POSTGRES_USER}:"
        f"{settings.POSTGRES_PASSWORD}@"
        f"{settings.POSTGRES_HOST}:"
        f"{settings.POSTGRES_PORT}/"
        f"{settings.POSTGRES_DB}"
    )


# Database engine
engine = create_engine(
    build_database_url(),
    pool_pre_ping=True,
    echo=settings.DEBUG
)

# Session maker
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for models
Base = declarative_base()


def get_db():
    """Har request ke liye naya DB session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Startup pe tables create karta hai"""
    Base.metadata.create_all(bind=engine)
