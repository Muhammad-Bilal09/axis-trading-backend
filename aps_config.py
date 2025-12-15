from pydantic_settings import BaseSettings
from typing import Optional
# APS Market Intelligence - Engine Configuration
from pathlib import Path
from datetime import datetime

class Settings(BaseSettings):
    """Application configuration settings"""
    
    # Database
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    
    # JWT
    SECRET_KEY: str  # map to JWT_SECRET
    ALGORITHM: str = "HS256"  # map to JWT_ALGORITHM
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Demo User
    DEMO_USER_EXPIRY_DAYS: int = 5
    
    # Application
    APP_NAME: str = "Axis Trade Market"
    DEBUG: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # ignore any extra fields
    
    @property
    def DATABASE_URL(self) -> str:
        """Dynamically construct DATABASE_URL from individual components"""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"


settings = Settings()







# Directory paths
ENGINE_DIR = Path(__file__).parent
PROJECT_ROOT = ENGINE_DIR.parent
INPUT_DIR = PROJECT_ROOT / "aps/input"
OUTPUT_DIR = PROJECT_ROOT / "aps/output"
ASSETS_DIR = PROJECT_ROOT / "aps/assets"
ALIASES_DIR = PROJECT_ROOT / "aps/aliases"

# Branding
LOGO_FILE = "APS_Master_Logo.png"
COMPANY_NAME = "Axis Property Solutions"
TAGLINE = "Clean Data You Can Trust"
SUBTITLE = "Automated Market Intelligence & Predictive Data Analysis – Powered by Axis AI Intelligence™"

# Brand Colors (Hex)
BRAND_COLORS = {
    "teal": "#00B4AA",
    "yellow": "#FFC300",
    "red": "#E74C3C",
    "dark": "#111111",
    "gray": "#666666",
    "light_gray": "#F5F7F8",
    "white": "#FFFFFF"
}

# Fonts
PRIMARY_FONT = "Helvetica"
FALLBACK_FONT = "Arial"

# Schema enforcement
STRICT_SCHEMA = True

# Required standardized headers (output columns)
REQUIRED_HEADERS = [
    "Owner Name",
    "Mail Address",
    "Property Address",
    "City",
    "State",
    "ZIP",
    "EstValue",
    "TotalLoanBal",
    "LastLoanDate",
    "Equity %",
    "LTV %",
    "Loan_Age_Mo",
    "APS_Score",
    "APS_Tier",
    "CCI"
]

# Optional headers (nice to have)
OPTIONAL_HEADERS = [
    "APN",
    "County",
    "Bedrooms",
    "Bathrooms",
    "Square Feet",
    "Year Built",
    "Lot Size"
]

# Scoring parameters
SCORING_CONFIG = {
    "equity_weight": 0.4,
    "ltv_weight": 0.3,
    "age_factor": 30,
    "age_divisor": 60,
    "cci_score_weight": 0.6,
    "cci_age_weight": 0.4,
    "min_equity": 0,
    "max_equity": 100,
    "min_ltv": 0,
    "max_ltv": 100,
    "min_loan_age": 0,
    "max_loan_age": 600,
    "tier_1_threshold": 80,  # Platinum
    "tier_2_threshold": 60,  # Gold/Silver
    # Below 60 = Nurture
}

# APS Tier definitions
APS_TIERS = {
    1: "Platinum",
    2: "Gold",
    3: "Silver",
    4: "Nurture"
}

# Health check configuration
HEALTH_CHECK_CONFIG = {
    "min_rows": 1,
    "max_duplicate_headers": 0,
    "required_completeness": 0.95,  # 95% of rows must pass sanity checks
    "equity_range": (0, 100),
    "ltv_range": (0, 100),
    "loan_age_range": (0, 600)
}

# PDF Report configuration
PDF_CONFIG = {
    "page_width": 8.5 * 72,  # Letter size in points
    "page_height": 11 * 72,
    "margin": 36,  # 0.5 inch
    "title_size": 18,
    "heading_size": 14,
    "body_size": 10,
    "small_size": 8,
    "dpi": 300  # For rasterized maps
}

# Date formats
DATE_FORMATS = [
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%Y/%m/%d",
    "%m-%d-%Y",
    "%d-%m-%Y",
    "%b %d, %Y",
    "%B %d, %Y",
    "%Y%m%d"
]

# Current date
CURRENT_DATE = datetime.now()

def ensure_directories():
    """Create necessary directories if they don't exist"""
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    ALIASES_DIR.mkdir(parents=True, exist_ok=True)

# Initialize directories on import
ensure_directories()