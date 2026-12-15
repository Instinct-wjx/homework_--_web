from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    database_url: str = 'postgresql+psycopg://mayuan:mayuan@127.0.0.1:5432/mayuan'
    public_origin: str = 'http://127.0.0.1:3000'
    cookie_secure: bool = False
    model_config = SettingsConfigDict(env_file='.env',extra='ignore')
settings=Settings()
