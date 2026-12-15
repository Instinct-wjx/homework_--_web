from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    database_url: str = 'postgresql+psycopg://mayuan:mayuan@127.0.0.1:5432/mayuan'
    public_origin: str = 'http://localhost:3000'
    admin_username: str = ''
    cookie_secure: bool = False
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[1] / '.env',extra='ignore')
settings=Settings()
