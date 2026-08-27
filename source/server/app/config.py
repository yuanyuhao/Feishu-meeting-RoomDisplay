from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env" if Path(".env").exists() else "../.env",
        extra="ignore",
    )

    app_env: str = "development"
    app_base_url: str = "http://localhost:8080"
    app_timezone: str = "Asia/Shanghai"
    database_url: str = "sqlite:///./data/meeting-room.db"
    admin_pin: str = "change-this-pin"
    feishu_mode: str = "mock"
    feishu_app_id: str = ""
    feishu_app_secret: str = ""
    feishu_base_url: str = "https://open.feishu.cn"
    server_host: str = "0.0.0.0"
    server_port: int = 8080
    upload_dir: str = "./data/uploads"
    firewall_remote_address: str = "LocalSubnet"

    @field_validator("app_timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        ZoneInfo(value)
        return value

@lru_cache
def get_settings() -> Settings:
    return Settings()
