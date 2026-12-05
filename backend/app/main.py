
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS

from app.routes.auth import router as auth_router

from app.routes.profile import router as profile_router

from app.routes.schemes import router as schemes_router

from app.routes.eligibility import (
    router as eligibility_router
)


app = FastAPI(

    title="Smart Yojana API",

    description=(
        "AI-powered government scheme discovery, "
        "eligibility checking and citizen assistance."
    ),

    version="1.1.0",

)


# ==========================================
# CORS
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


# ==========================================
# ROOT
# ==========================================

@app.get("/", tags=["General"])
def root():

    return {
        "project": "Smart Yojana",
        "track": "Glass Wall - GovTech",
        "problem_statement": "GT04",
        "version": "1.1.0",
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
