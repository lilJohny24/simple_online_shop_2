from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from costumers.repository.costumer import CostumerRepository
from costumers.repository.costumer_cache import CostumerCache
from costumers.service import CostumerService
from infastructure.cache.accessor import get_redis_connection
from infastructure.database.database import get_db_session
from sellers.repository.cache_seller import SellerCache
from sellers.repository.seller import SellerRepository
from sellers.service import SellerService


async def get_seller_cache() -> SellerCache:
    redis_connection = get_redis_connection()
    return SellerCache(redis_connection)

async def get_costumer_cache() -> CostumerCache:
    redis_connection = get_redis_connection()
    return CostumerCache(redis_connection)
    


async def get_seller_repository(db_session: AsyncSession = Depends(get_db_session)) -> SellerRepository:
    return SellerRepository(db_session)


async def get_seller_service(
        seller_repository: SellerRepository = Depends(get_seller_repository),
        seller_cache: SellerCache = Depends(get_seller_cache)  # Исправь имя
) -> SellerService:
    return SellerService(
        seller_repository=seller_repository,
        seller_cache=seller_cache  # Передавай кэш в сервис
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


