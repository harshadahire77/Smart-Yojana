
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS

from app.routes.auth import router as auth_router
from app.routes.profile import router as profile_router
from app.routes.schemes import router as schemes_router
from app.routes.eligibility import router as eligibility_router
from app.routes.saved_schemes import router as saved_schemes_router
from app.routes.documents import router as documents_router
from app.routes.recommendations import router as recommendations_router
from app.routes.search import router as search_router


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(

    title="Smart Yojana API",

    description=(
        "AI-powered government scheme discovery, "
        "ML recommendations, natural language search, "
        "eligibility checking, saved schemes, "
        "document checklists and citizen assistance."
    ),

    version="1.5.0",

)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(

    CORSMiddleware,

    allow_origins=ALLOWED_ORIGINS,

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],

)


# ==========================================
# API ROUTERS
# ==========================================

app.include_router(auth_router)

app.include_router(profile_router)

app.include_router(schemes_router)

app.include_router(eligibility_router)

app.include_router(saved_schemes_router)

app.include_router(documents_router)

app.include_router(recommendations_router)

app.include_router(search_router)


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/", tags=["General"])
def root():

    return {

        "project": "Smart Yojana",

        "track": "Glass Wall - GovTech",

        "problem_statement": "GT04",

        "version": "1.5.0",

        "status": "running",

    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/api/health", tags=["Health"])
def health_check():

    return {

        "status": "healthy",

        "service": "Smart Yojana Backend",

    }
