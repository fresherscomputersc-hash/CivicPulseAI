import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.complaints import router as complaints_router
from app.api.chat import router as chat_router
from app.api.analytics import router as analytics_router
from app.api.alerts import router as alerts_router

# Create FastAPI application
app = FastAPI(
    title="CivicPulse AI API",
    description="AI-powered Citizen Engagement & Public Services Command Center",
    version="1.0.0"
)

# Include API routers
app.include_router(complaints_router)
app.include_router(chat_router)
app.include_router(analytics_router)
app.include_router(alerts_router)

# Configure CORS for local development and frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static uploads directory exists before mounting
UPLOADS_DIR = Path(__file__).resolve().parent.parent / "static" / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# Mount static files route for uploaded complaint images/audio
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint to verify backend service is running."""
    return {
        "status": "ok",
        "service": "civicpulse-backend",
        "version": "1.0.0"
    }
