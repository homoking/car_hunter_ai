from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.core.logging import setup_logging

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Car Hunter AI",
    description="Monitors Iranian car marketplaces for undervalued vehicles.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)
