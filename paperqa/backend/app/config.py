from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    API_KEY: str
    BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    MODEL_NAME: str = "qwen3-max"
    EMBEDDING_MODEL: str = "text-embedding-v3"
    
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    PAPERS_DIR: Path = DATA_DIR / "papers"
    NOTES_DIR: Path = DATA_DIR / "notes"
    CHROMA_DIR: Path = DATA_DIR / "chroma_db"
    DATABASE_PATH: Path = DATA_DIR / "paperqa.db"
    
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50
    TOP_K: int = 5
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

for dir_path in [settings.DATA_DIR, settings.PAPERS_DIR, settings.NOTES_DIR, settings.CHROMA_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)
