from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Chatbot UNICA"
    environment: str = "development"
    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/chatbot_unica"
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3"
    embedding_model: str = "nomic-embed-text"
    chroma_persist_dir: str = "./chroma_db"
    scrape_domain: str = "https://unica.cu"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
