from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings, enabled
from .database import initialize
from .core.seed_data import seed
from .routers import fields, alerts, ndvi, weather, predict
from .services import gee_service, ml_service


@asynccontextmanager
async def lifespan(app):
    # Prepare shared resources once at startup instead of reloading for each request.
    initialize()
    seed()
    gee_service.initialize()
    ml_service.load()
    yield


app = FastAPI(title=settings["APP_NAME"], lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_headers=["*"], allow_methods=["*"]
)
for module in (fields, alerts, ndvi, weather, predict):
    app.include_router(module.router)


@app.get("/health")
def health():
    return dict(status="ok", model_loaded=ml_service.model is not None)


@app.get("/")
def status():
    return dict(
        app=settings["APP_NAME"],
        field=settings["FIELD_NAME"],
        gee_enabled=enabled,
        docs="/docs",
        **health()
    )
