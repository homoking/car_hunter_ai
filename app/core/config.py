from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://car_hunter:password@localhost:5432/car_hunter"
    redis_url: str = "redis://localhost:6379/0"
    telegram_bot_token: str = ""
    undervalued_threshold: float = 0.9
    scrape_interval_minutes: int = 15
    market_average_interval_hours: int = 1


settings = Settings()
