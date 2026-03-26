"""
Real Estate AI Demo — FastAPI Backend
Exhibition-grade conversational AI sales agent
"""

import asyncio
import os
import sys
from contextlib import asynccontextmanager

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

# Configure logger
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:HH:mm:ss}</green> | <level>{level:<8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO",
)

# Import routes
from api.routes.properties import router as properties_router
from api.routes.appointments import router as appointments_router
from api.routes.leads import router as leads_router
from api.routes.dashboard import router as dashboard_router
from api.routes.conversation import router as conversation_router
from api.routes.amenities import router as amenities_router

# Import DB
from db.database import engine, Base, get_db
from db.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown"""
    logger.info("🚀 Starting Real Estate AI Demo Backend...")

    # Create tables
    async with engine.begin() as conn:
        from db import models  # noqa: F401 — register all models
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Database tables created")

    # Seed data if empty
    await seed_database()
    logger.info("✅ Seed data loaded")

    # Initialize knowledge base
    try:
        from knowledge.loader import initialize_knowledge_base
        await asyncio.to_thread(initialize_knowledge_base)
        logger.info("✅ Knowledge base initialized")
    except Exception as e:
        logger.warning(f"⚠️  Knowledge base init skipped: {e}")

    # Embed property profiles for semantic matching
    try:
        from knowledge.property_embedder import embed_property_profiles
        await asyncio.to_thread(embed_property_profiles)
        logger.info("✅ Property profiles embedded")
    except Exception as e:
        logger.warning(f"⚠️  Property embedding skipped: {e}")

    yield

    # Shutdown
    await engine.dispose()
    logger.info("👋 Backend shutdown complete")


# Create app
app = FastAPI(
    title="Real Estate AI Demo",
    description="Exhibition-grade conversational AI sales agent for real estate",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routes
app.include_router(properties_router, prefix="/api/properties", tags=["Properties"])
app.include_router(appointments_router, prefix="/api/appointments", tags=["Appointments"])
app.include_router(leads_router, prefix="/api/leads", tags=["Leads"])
app.include_router(dashboard_router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(amenities_router, prefix="/api/amenities", tags=["Amenities"])
app.include_router(conversation_router, prefix="/ws", tags=["Conversation"])


@app.get("/")
async def root():
    return {"status": "ok", "message": "Real Estate AI Demo Backend", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy", "services": {"ollama": True, "database": True}}


if __name__ == "__main__":
    port = int(os.getenv("BACKEND_PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
