from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.plate_templates import router as plate_templates_router
from app.api.devices import router as devices_router
from app.api.protocols import router as protocols_router
from app.api.runs import router as runs_router
from app.api.wells import router as wells_router
from app.api.plate_maps import router as plate_maps_router
from app.api.websocket import router as websocket_router
from app.api.audit import router as audit_router
from app.api.auth import router as auth_router, seed_admin
from app.config import settings
from app.loggingConfig import setupLogging
from app.middleware.request_id import RequestIdMiddleware
from app.middleware.access_log import AccessLogMiddleware

# Initialise structured logging as early as possible
setupLogging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup and shutdown logic."""
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        seed_admin(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    """FastAPI application factory."""
    app = FastAPI(
        title="Lab Dispenser Control Plane",
        description="Backend API for the Laboratory Liquid Dispenser Control Plane",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Logging middleware — order matters: RequestId outermost, then AccessLog
    app.add_middleware(AccessLogMiddleware)
    app.add_middleware(RequestIdMiddleware)

    app.include_router(plate_templates_router)
    app.include_router(devices_router)
    app.include_router(protocols_router)
    app.include_router(runs_router)
    app.include_router(wells_router)
    app.include_router(plate_maps_router)
    app.include_router(websocket_router)
    app.include_router(audit_router)
    app.include_router(auth_router)

    @app.get("/health")
    async def health_check():
        return {"status": "ok"}

    return app


app = create_app()
