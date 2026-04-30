"""Application configuration — pydantic-settings, reads from env."""

from functools import lru_cache

from pydantic import AnyUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    environment: str = "development"
    brand_name: str = "Maghreb Insights"
    brand_domain: str = "maghrebinsights.co"
    secret_key: str = "dev-secret-change-in-production"

    # DB
    database_url: str = "postgresql://postgres:postgres@localhost:5432/maghreb"

    # Redis / arq
    redis_url: str = "redis://localhost:6379/0"

    # Supabase
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_single: str = ""
    stripe_price_quarterly: str = ""

    # R2 / Minio
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket: str = "maghreb-reports"
    r2_public_url: str = ""
    minio_endpoint: str = "http://localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "maghreb-reports"

    # Anthropic
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"

    # Resend
    resend_api_key: str = ""
    resend_from: str = "reports@maghrebinsights.co"
    resend_audience_id: str = ""

    # Report generation
    disclosure_threshold: int = 30
    report_output_dir: str = "./data/reports"
    report_templates_dir: str = "./reports/templates"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def storage_endpoint(self) -> str:
        return self.r2_public_url or self.minio_endpoint


@lru_cache
def get_settings() -> Settings:
    return Settings()
