
import os
from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# BASE DIRECTORY AND ENVIRONMENT VARIABLES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

APP_NAME = "Smart Yojana API"
APP_VERSION = "1.0.0"


# ==========================================
# CLERK AUTHENTICATION CONFIGURATION
# ==========================================

CLERK_SECRET_KEY = os.getenv(
    "CLERK_SECRET_KEY", ""
)

CLERK_ISSUER = os.getenv(
    "CLERK_ISSUER", ""
).rstrip("/")

CLERK_JWKS_URL = os.getenv(
    "CLERK_JWKS_URL", ""
)


# ==========================================
# FRONTEND CONFIGURATION
# ==========================================

FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173"
).rstrip("/")


# ==========================================
# CORS CONFIGURATION
# ==========================================

ALLOWED_ORIGINS = [
    FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

ALLOWED_ORIGINS = list(dict.fromkeys(ALLOWED_ORIGINS))


# ==========================================
# SUPABASE DATABASE CONFIGURATION
# ==========================================

SUPABASE_URL = os.getenv(
    "SUPABASE_URL", ""
).rstrip("/")

SUPABASE_SECRET_KEY = os.getenv(
    "SUPABASE_SECRET_KEY", ""
)
