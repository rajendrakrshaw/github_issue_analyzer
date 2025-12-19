import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # App info
    PROJECT_NAME: str = "GitHub Issue Analyzer"
    PROJECT_VERSION: str = "1.0.0"

    # Database (Docker-safe SQLite)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:////data/issues.db"
    )

    # Ollama (Local LLM)
    OLLAMA_BASE_URL: str = os.getenv(
        "OLLAMA_BASE_URL",
        "http://ollama:11434"
    )

    # 🔥 Default MUST be tinyllama (fast & reliable)
    OLLAMA_MODEL: str = os.getenv(
        "OLLAMA_MODEL",
        "tinyllama"
    )

    # GitHub
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN")


settings = Settings()
