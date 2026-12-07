from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.api import auth, family_members, tasks, occurrences, dashboard, notifications
from app.services.scheduler import start_scheduler, stop_scheduler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="HomeHub — Family Task Management Dashboard",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(family_members.router)
app.include_router(tasks.router)
app.include_router(occurrences.router)
app.include_router(dashboard.router)
app.include_router(notifications.router)


@app.on_event("startup")
async def startup_event():
    """Start background scheduler on application startup."""
    logger.info("Starting HomeHub backend...")
    start_scheduler()


@app.on_event("shutdown")
async def shutdown_event():
    """Stop background scheduler on application shutdown."""
    logger.info("Shutting down HomeHub backend...")
    stop_scheduler()


@app.get("/api/health")
def health_check():
    return {"status": "ok", "version": settings.APP_VERSION}
