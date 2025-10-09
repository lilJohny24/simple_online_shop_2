from pydantic import BaseModel
import secrets

class Settings(BaseModel):
    DB_HOST: str = 'db'
    DB_PORT: str = 5432
    DB_USER: str = 'postgres'
    DB_PASSWORD: str = 'password'
    DB_DRIVER: str = 'postgresql+asyncpg'
    DB_NAME: str = 'online_shop'
    CACHE_HOST: str = 'cache'
    CACHE_PORT: int = 6379
    CACHE_DB: int = 0

    

    @property
    def db_url(self):
        return f'{self.DB_DRIVER}://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'