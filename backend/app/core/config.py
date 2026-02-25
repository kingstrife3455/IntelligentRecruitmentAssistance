from typing import List, Optional, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "TalentScout AI"
    API_V1_STR: str = "/api/v1"
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # LLM
    GOOGLE_API_KEY: str
    OPENAI_API_KEY: str | None = None
    MOONSHOT_API_KEY: str | None = None
    TAVILY_API_KEY: str

    # Database

    # Vector DB
    CHROMA_DB_DIR: str = "./data/chroma_db"
    
    # Data Dirs
    HR_GUIDELINES_DIR: str = "./data/hr_guidelines"
    TECH_KNOWLEDGE_DIR: str = "./data/tech_knowledge"
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore"
    )

settings = Settings()
