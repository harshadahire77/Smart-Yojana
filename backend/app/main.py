
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS
from app.routes.auth import router as auth_router


# FastAPI application

app = FastAPI(
    title="Smart Yojana API",
    description=(
        "AI-powered government scheme discovery, "
        "eligibility checking and citizen assistance."
    ),
    version="1.0.0",
)


# CORS configuration

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register authentication router

app.include_router(auth_router)


# Root endpoint

@app.get("/", tags=["General"])
def root():
    return {
        "project": "Smart Yojana",
        "track": "Glass Wall - GovTech",
        "problem_statement": "GT04",
        "version": "1.0.0",
        "status": "running",
    }


# Backend health check

@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "Smart Yojana Backend",
    }
