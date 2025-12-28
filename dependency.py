from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from costumers.repository.costumer import CostumerRepository
from costumers.repository.costumer_cache import CostumerCache
from costumers.service import CostumerService
from exceptions import TokenExpired, TokenNotCorrect
from infastructure.cache.accessor import get_redis_connection
from infastructure.database.database import get_db_session
from sellers.auth.client.google import GoogleClient
from sellers.auth.client.yandex import YandexClient
from sellers.auth.service import AuthService
from sellers.repository.cache_product import ProductCache
from sellers.repository.cache_seller import SellerCache
from sellers.repository.seller import SellerRepository
from sellers.service import SellerService
from sellers.user_profile.repository import UserRepository
from sellers.user_profile.service import UserService
from settings import Settings

from exceptions import TokenExpired, TokenNotCorrect


# Добавил эти импорты:
from costumers.auth.client.google import GoogleClient as CostumerGoogleClient
from costumers.auth.client.yandex import YandexClient as CostumerYandexClient
from costumers.auth.service import AuthService as CostumerAuthService
from costumers.user_profile.repository import UserRepository as CostumerUserRepository
from costumers.user_profile.service import UserService as CostumerUserService

from sellers.auth.client.google import GoogleClient as SellerGoogleClient
from sellers.auth.client.yandex import YandexClient as SellerYandexClient
from sellers.auth.service import AuthService as SellerAuthService
from sellers.user_profile.repository import UserRepository as SellerUserRepository
from sellers.user_profile.service import UserService as SellerUserService

security = HTTPBearer()


async def get_seller_cache() -> SellerCache:
    redis_connection = get_redis_connection()
    return SellerCache(redis_connection)

async def get_costumer_cache() -> CostumerCache:
    redis_connection = get_redis_connection()
    return CostumerCache(redis_connection)

async def get_product_cache() -> ProductCache:
    redis_connection = get_redis_connection()
    return ProductCache(redis_connection)
    


async def get_seller_repository(db_session: AsyncSession = Depends(get_db_session)) -> SellerRepository:
    return SellerRepository(db_session)


async def get_seller_service(
        seller_repository: SellerRepository = Depends(get_seller_repository),
        seller_cache: SellerCache = Depends(get_seller_cache),
        product_cache: ProductCache = Depends(get_product_cache)
) -> SellerService:
    return SellerService(
        seller_repository=seller_repository,
        seller_cache=seller_cache,
        product_cache=product_cache  # Передавай кэш в сервис
    )



async def get_costumer_repository(db_session: AsyncSession = Depends(get_db_session)) -> CostumerRepository:
    return CostumerRepository(db_session)


async def get_costumer_service(
        costumer_repository: CostumerRepository = Depends(get_costumer_repository),
        costumer_cache: CostumerCache = Depends(get_costumer_cache)  # Исправь имя
) -> CostumerService:
    return CostumerService(
        costumer_repository=costumer_repository,
        costumer_cache=costumer_cache  # Передавай кэш в сервис
    )







# Для sellers:
async def get_seller_google_client() -> SellerGoogleClient:
    return SellerGoogleClient(settings=Settings())

async def get_seller_yandex_client() -> SellerYandexClient:
    return SellerYandexClient(settings=Settings())

# Для costumers:
async def get_costumer_google_client() -> CostumerGoogleClient:
    return CostumerGoogleClient(settings=Settings())

async def get_costumer_yandex_client() -> CostumerYandexClient:
    return CostumerYandexClient(settings=Settings())



async def get_auth_costumer_repository(db: AsyncSession = Depends(get_db_session)) -> CostumerUserRepository:
    return CostumerUserRepository(db_session=db)

async def get_auth_seller_repository(db: AsyncSession = Depends(get_db_session)) -> SellerUserRepository:
    return SellerUserRepository(db_session=db)






async def get_auth_costumer_service(
    user_repository: CostumerUserRepository = Depends(get_auth_costumer_repository), 
    google_client: CostumerGoogleClient = Depends(get_costumer_google_client), 
    yandex_client: CostumerYandexClient = Depends(get_costumer_yandex_client), 
) -> CostumerAuthService:
    return CostumerAuthService(
        user_repository=user_repository,
        settings=Settings(), 
        google_client=google_client,  
        yandex_client=yandex_client
    )

async def get_auth_seller_service(
    user_repository: SellerUserRepository = Depends(get_auth_seller_repository), 
    google_client: SellerGoogleClient = Depends(get_seller_google_client), 
    yandex_client: SellerYandexClient = Depends(get_seller_yandex_client), 
) -> SellerAuthService:
    return SellerAuthService(
        user_repository=user_repository,
        settings=Settings(), 
        google_client=google_client,  
        yandex_client=yandex_client
    )

async def get_auth_c_service(
    user_repo: CostumerUserRepository = Depends(get_auth_costumer_repository),   
    auth_service: CostumerAuthService = Depends(get_auth_costumer_service)
) -> CostumerUserService:
    return CostumerUserService(user_repository=user_repo, auth_service=auth_service)

async def get_auth_s_service(
    user_repo: SellerUserRepository = Depends(get_auth_seller_repository),   
    auth_service: SellerAuthService = Depends(get_auth_seller_service)
) -> SellerUserService:
    return SellerUserService(user_repository=user_repo, auth_service=auth_service)







# JWT Authentication dependency
async def get_current_costumer(
    credentials: HTTPAuthorizationCredentials = Security(security),
    auth_service: CostumerAuthService = Depends(get_auth_costumer_service)
) -> dict:
    try:
        user_id = auth_service.get_user_id_from_access_token(credentials.credentials)
        return {"user_id": user_id}
    except TokenExpired:
        raise HTTPException(status_code=401, detail="Token expired")
    except TokenNotCorrect:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    

async def get_current_seller(
    credentials: HTTPAuthorizationCredentials = Security(security),
    auth_service: SellerAuthService = Depends(get_auth_seller_service)
) -> dict:
    try:
        user_id = auth_service.get_user_id_from_access_token(credentials.credentials)
        return {"user_id": user_id}
    except TokenExpired:
        raise HTTPException(status_code=401, detail="Token expired")
    except TokenNotCorrect:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Could not validate credentials")