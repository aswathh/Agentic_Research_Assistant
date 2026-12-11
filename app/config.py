from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    groq_api_key: str
    groq_model: str = "openai/gpt-oss-120b"
    qdrant_url: str = "http://localhost:6333"
    collection: str = "docs"
    mcp_url: str = "http://localhost:8001/mcp"

settings = Settings()