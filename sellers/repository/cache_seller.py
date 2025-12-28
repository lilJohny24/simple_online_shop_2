from redis import asyncio as Redis 
from sellers.user_profile.schema import SellerSchema


class SellerCache:
    def __init__(self, redis: Redis):
        self.redis = redis

    async def get_sellers(self) -> list[SellerSchema]:
        async with self.redis as redis:
            seller_json = await redis.lrange('sellers', 0, -1)
            return [SellerSchema.model_validate_json(seller.decode('utf-8')) for seller in seller_json]

    async def set_sellers(self, sellers: list[SellerSchema]):
        seller_json = [seller.json() for seller in sellers]
        async with self.redis as redis:
            await redis.lpush('sellers', *seller_json)           

    async def clear_sellers_cache(self):
        """Очистить кэш продавцов"""
        async with self.redis as redis:
            await redis.delete('sellers')