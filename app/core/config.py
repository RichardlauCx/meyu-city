from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "MEYU CITY"
    database_url: str = "sqlite:///./meyu_city.db"
    secret_key: str = "change-me-in-production"
    token_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    model_provider: str = "local"
    default_locale: str = "ms"

    class Config:
        env_prefix = "MEYU_"


settings = Settings()
