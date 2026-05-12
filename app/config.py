from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for OCR and optional AI refinement."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Exam Paper Submission"
    upload_dir: Path = Field(default=Path("uploads"))
    output_dir: Path = Field(default=Path("outputs"))
    max_upload_mb: int = 25

    ocr_engine: str = Field(default="tesseract", description="tesseract or qwen_vl")
    tesseract_language: str = Field(default="eng")

    ai_base_url: str = Field(default="http://localhost:11434/v1")
    ai_api_key: str = Field(default="ollama")
    ai_model: str = Field(default="qwen2.5vl:7b")
    ai_timeout_seconds: float = Field(default=120.0)
    ai_refine_enabled: bool = Field(default=False)

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
