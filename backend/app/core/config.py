from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    APP_NAME: str = "project1"
    DATABASE_URL: str = "mysql+pymysql://root:123456@127.0.0.1:3306/customer_enable?charset=utf8mb4"
    SECRET_KEY: str = "dev-secret-change-me"
    TOKEN_TTL_MINUTES: int = 120
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.deepseek.com"
    LLM_MODEL: str = "deepseek-chat"


settings = Settings()