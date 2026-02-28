from fastapi import FastAPI
from app.core.logging import setup_logging
from app.api.v1 import auth, projects

setup_logging()

app = FastAPI(title="FastAPI Production App")

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["Projects"])


@app.get("/health")
async def health():
    return {"status": "ok"}