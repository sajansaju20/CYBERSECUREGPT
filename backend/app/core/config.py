"""
CyberSecureGPT Core Configuration
Handles environment-based application, security, LLM, RAG, Threat Intelligence, and APK service settings.
"""

from typing import List, Optional, Union
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application Info
    APP_NAME: str = "CyberSecureGPT"
    APP_VERSION: str = "2.4.0"
    APP_TAGLINE: str = "Learn. Investigate. Defend."
    DEBUG: bool = True

    # Server Network Binding
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    # CORS & Frontend URLs
    FRONTEND_URL: Optional[str] = None
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001"

    # Primary LLM Configuration (Local Ollama by default)
    LLM_PROVIDER: str = "ollama"
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b"
    OLLAMA_FALLBACK_MODEL: str = "mistral:latest"
    OLLAMA_MAX_TOKENS: int = 384
    OLLAMA_TOP_P: float = 0.9
    OLLAMA_TEMPERATURE: float = 0.6
    OLLAMA_TIMEOUT_SECONDS: float = 180.0  # 3 minutes for reliable local CPU inference

    # Memory & Context Window
    MEMORY_WINDOW_SIZE: int = 6  # Keep last 6 turns for CPU LLM performance
    MAX_PROMPT_CHARS: int = 4000
    CTF_MAX_CONTEXT_CHARS: int = 2500

    # Database & Session Storage
    MONGO_URI: str = "mongodb://mongodb:27017"
    MONGO_DB: str = "cybersecuregpt"

    # RAG & Knowledge Base Configuration (Local-First ChromaDB)
    RAG_ENABLED: bool = True
    CHROMA_PERSIST_DIRECTORY: str = "./data/chroma"
    CHROMA_COLLECTION_NAME: str = "cybersecuregpt_docs"
    RAG_EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    RAG_CHUNK_SIZE: int = 500
    RAG_CHUNK_OVERLAP: int = 50
    RAG_TOP_K: int = 3
    RAG_MIN_RELEVANCE: float = 0.30
    RAG_MAX_CONTEXT_CHARS: int = 4000
    RAG_MAX_CONTEXT_TOKENS: int = 1000
    RAG_CACHE_TTL: int = 900

    # Threat Intelligence Configuration & API Keys (Strictly Optional)
    NVD_API_KEY: Optional[str] = None
    VIRUSTOTAL_API_KEY: Optional[str] = None
    ABUSEIPDB_API_KEY: Optional[str] = None
    SHODAN_API_KEY: Optional[str] = None
    THREAT_INTEL_CACHE_TTL: int = 900  # 15 minutes TTL for threat cache
    THREAT_INTEL_HTTP_TIMEOUT: float = 8.0  # 8 second network timeout

    # APK Analysis Services Configuration (Strictly Optional)
    MOBSF_URL: Optional[str] = None
    MOBSF_API_KEY: Optional[str] = None
    JADX_PATH: Optional[str] = None
    APK_TEMP_DIR: str = "./data/tmp/apk"

    # Security & Upload Limits
    MAX_UPLOAD_SIZE_MB: int = 25
    ALLOWED_EXTENSIONS: List[str] = [
        "txt", "log", "json", "py", "js", "ts", "go", "c", "cpp",
        "sql", "sh", "pdf", "apk", "png", "jpg", "jpeg", "webp", "md"
    ]
    RATE_LIMIT_PER_MINUTE: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    def get_cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins and optional FRONTEND_URL into a unified list."""
        origins = []
        if isinstance(self.CORS_ORIGINS, list):
            origins.extend(self.CORS_ORIGINS)
        elif isinstance(self.CORS_ORIGINS, str):
            origins.extend([origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()])

        if self.FRONTEND_URL and self.FRONTEND_URL.strip():
            url = self.FRONTEND_URL.strip().rstrip("/")
            if url not in origins:
                origins.append(url)

        return origins


settings = Settings()