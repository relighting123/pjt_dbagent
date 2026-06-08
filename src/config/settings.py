from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    # Yeoro Oracle DB
    yeoro_db_user: str = Field(validation_alias="YEORO_DB_USER")
    yeoro_db_password: str = Field(validation_alias="YEORO_DB_PASSWORD")
    yeoro_db_tns: str = Field(default="", validation_alias="YEORO_DB_TNS")
    yeoro_db_dsn: str = Field(default="", validation_alias="YEORO_DB_DSN")
    tns_admin: str = Field(default="", validation_alias="TNS_ADMIN")

    # Sarang (사내 LLM)
    sarang_api_base_url: str = Field(validation_alias="SARANG_API_BASE_URL")
    sarang_api_key: str = Field(validation_alias="SARANG_API_KEY")
    sarang_model_name: str = Field(
        default="sarang-chat", validation_alias="SARANG_MODEL_NAME"
    )

    # Queries
    queries_config_path: str = Field(
        default="config/queries.yaml", validation_alias="QUERIES_CONFIG_PATH"
    )

    # Agent
    max_query_rows: int = Field(default=500, validation_alias="MAX_QUERY_ROWS")
    llm_temperature: float = Field(default=0.1, validation_alias="LLM_TEMPERATURE")

    def load_queries(self) -> dict:
        path = Path(self.queries_config_path)
        if not path.exists():
            return {"queries": {}, "descriptions": {}}
        with path.open(encoding="utf-8") as f:
            return yaml.safe_load(f) or {"queries": {}, "descriptions": {}}


@lru_cache
def get_settings() -> Settings:
    return Settings()
