from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings managed via environment variables.
    """

    # Server Settings
    PORT: int = Field(default=8000)
    PUBLIC_BASE_URL: str = Field(default="http://localhost:8000")
    SPA_CONSENT_URL: str = Field(default="http://localhost:5173/oauth/consent")

    # Firebase Settings
    FIREBASE_PROJECT_ID: str = Field(default="match-the-reel")

    # OAuth Settings
    OAUTH_CODE_EXPIRE_SECONDS: int = Field(default=600)  # 10 minutes
    OAUTH_TOKEN_EXPIRE_SECONDS: int = Field(default=3600)  # 1 hour
    OAUTH_REFRESH_TOKEN_EXPIRE_SECONDS: int = Field(default=2592000)  # 30 days

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
