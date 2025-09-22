from fastapi import FastAPI
from app.api import routes
from app.core.config import init_db
from contextlib import asynccontextmanager
from typing import AsyncGenerator

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

# include routes
app.include_router(routes.router)
