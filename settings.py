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

    JWT_SECRET_KEY: str = 'secret_key' 
    JWT_ENCODE_ALGORITHM: str = 'HS256'
    
    # Google OAuth - разные redirect URI для разных типов пользователей
    GOOGLE_CLIENT_ID: str = '502239718197-n7c12nkk2vpqskleiqfihlg3n9g9uin2.apps.googleusercontent.com'
    GOOGLE_SECRET_KEY: str = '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'
    
    # ИСПРАВЛЕНО: убрал лишний /auth
   # GOOGLE_REDIRECT_URI_COSTUMER: str = 'http://localhost:8000/costumer/auth/google'
    #GOOGLE_REDIRECT_URI_SELLER: str = 'http://localhost:8000/seller/auth/google'
    
    GOOGLE_TOKEN_URL: str = 'https://accounts.google.com/o/oauth2/token'
    
    # Yandex OAuth - разные redirect URI для разных типов пользователей
    YANDEX_CLIENT_ID: str = 'da30003703444a60b5abc10bcf3338a1'
    YANDEX_CLIENT_SECRET: str = '3f3366cf7cb645fb94d8eb874ccd365d'
    # ИСПРАВЛЕНО: убрал лишний /auth
    
    #YANDEX_REDIRECT_URI_COSTUMER: str = 'http://localhost:8000/costumer/auth/yandex'
    #YANDEX_REDIRECT_URI_SELLER: str = 'http://localhost:8000/seller/auth/yandex'
    YANDEX_TOKEN_URL: str = 'https://oauth.yandex.ru/token'


    
    GOOGLE_REDIRECT_URI: str = 'http://localhost:8000/auth/google'
    YANDEX_REDIRECT_URI: str = 'http://localhost:8000/auth/yandex'

    # И используйте везде эти:
    GOOGLE_REDIRECT_URI_SELLER: str = 'http://localhost:8000/auth/google'
    GOOGLE_REDIRECT_URI_COSTUMER: str = 'http://localhost:8000/auth/google'

    YANDEX_REDIRECT_URI_SELLER: str = 'http://localhost:8000/auth/yandex'
    YANDEX_REDIRECT_URI_COSTUMER: str = 'http://localhost:8000/auth/yandex'


    @property
    def db_url(self):
        return f'{self.DB_DRIVER}://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}'
    
    
    @property
    def google_redirect_url_costumer(self) -> str:
        return f'https://accounts.google.com/o/oauth2/auth?response_type=code&client_id={self.GOOGLE_CLIENT_ID}&redirect_uri={self.GOOGLE_REDIRECT_URI_COSTUMER}&scope=openid%20profile%20email&access_type=offline'
    
    @property
    def google_redirect_url_seller(self) -> str:
        return f'https://accounts.google.com/o/oauth2/auth?response_type=code&client_id={self.GOOGLE_CLIENT_ID}&redirect_uri={self.GOOGLE_REDIRECT_URI_SELLER}&scope=openid%20profile%20email&access_type=offline'
    
    # Yandex redirect URLs
    @property
    def yandex_redirect_url_costumer(self) -> str:
        return f'https://oauth.yandex.ru/authorize?response_type=code&client_id={self.YANDEX_CLIENT_ID}&redirect_uri={self.YANDEX_REDIRECT_URI_COSTUMER}'
    
    @property
    def yandex_redirect_url_seller(self) -> str:
        return f'https://oauth.yandex.ru/authorize?response_type=code&client_id={self.YANDEX_CLIENT_ID}&redirect_uri={self.YANDEX_REDIRECT_URI_SELLER}'