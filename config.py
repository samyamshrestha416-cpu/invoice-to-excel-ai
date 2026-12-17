from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    gemini_api_key:str
    database_url:str
    secret_key:str=Field(min_length=32)
    redis_url:str="redis://localhoost:6379/0"

    #geemini extraction settings
    default_model: str = "gemini-3.5-flash-lite"
    max_retries: int = 4
    max_upload_mb : int = 10

    #AUTH, RAte limit, quotas, cache TTL
    access_token_minutes: int = 60
    rate_limit_capacity : int =10
    rate_limit_per_minute : int =20
    login_rate_capacity: int =5
    daily_request_limit: int = 100
    daily_token_limit : int = 200_000
    cache_ttl_seconds: int =86400

settings = Settings()