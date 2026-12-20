from functools import lru_cache

from pydantic import BaseModel, Field


class Settings(BaseModel):
    app_name: str = "Medical Claim Processing System"
    app_version: str = "2.0.0"
    openai_api_key: str | None = Field(default=None, exclude=True)
    openai_model: str = "gpt-4o-mini"
    max_upload_size_bytes: int = 10 * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    import os

    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        max_upload_size_bytes=int(
            os.getenv("MAX_UPLOAD_SIZE_BYTES", str(10 * 1024 * 1024))
        ),
    )
