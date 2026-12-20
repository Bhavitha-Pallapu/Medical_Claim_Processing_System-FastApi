from fastapi import FastAPI

from app.api.routes import router
from app.core.config import get_settings


settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    description="Process and validate medical insurance claim documents.",
    version=settings.app_version,
)
app.include_router(router)


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
