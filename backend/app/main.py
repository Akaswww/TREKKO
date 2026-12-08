
import os
import asyncio
from app.api.routes import messaging
from app.api.routes import live_chat
from contextlib import asynccontextmanager, suppress
from app.api.routes import emergency
from app.services.safety_monitor import safety_monitor
from app.api.routes import checkin
from app.api.routes import alerts
os.environ["OMP_NUM_THREADS"] = "1"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

from app.api.routes import (
    health,
    navigation,
    safety,
    network,
    chat,
    telemetry,
    live,
    websocket
)

@asynccontextmanager
async def lifespan(app):

    task = asyncio.create_task(
        safety_monitor.run()
    )

    try:

        yield

    finally:

        task.cancel()

        with suppress(asyncio.CancelledError):

            await task

app = FastAPI(
    title="TREKKO API",
    description=(
        "AI-powered offline trekking communication, "
        "navigation and safety intelligence"
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# REST API routers

routers = [
    health.router,
    navigation.router,
    safety.router,
    network.router,
    chat.router,
    telemetry.router,
    live.router,
    alerts.router,
    messaging.router,
    emergency.router,
    checkin.router,
    live_chat.router
]



for router in routers:

    app.include_router(
        router,
        prefix=settings.API_PREFIX
    )


# WebSocket router

app.include_router(websocket.router)


@app.get("/")
def home():

    return {
        "application": "TREKKO",
        "status": "Backend running",
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "data_mode": settings.DATA_MODE,
        "websocket": "/ws/{session_id}"
    }
