from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = Field(validation_alias="OPENAI_API_KEY")
    brevo_api_key: str = Field(validation_alias="BREVO_API_KEY")
    cloudflare_api_token: str = Field(validation_alias="CLOUDFLARE_API_TOKEN")
