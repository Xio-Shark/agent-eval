from contextlib import asynccontextmanager

from fastapi import FastAPI

from config import get_settings
from database import Base, engine
from routers import auth_routes, todo_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


_s = get_settings()
app = FastAPI(title=_s.app_name, description=_s.app_summary, lifespan=lifespan)

app.include_router(auth_routes.router, prefix="/auth", tags=["auth"])
app.include_router(todo_routes.router, prefix="/todos", tags=["todos"])


@app.get("/health")
def health():
    return {"status": "ok"}
