# sellers/repository/cache_product.py

from redis import asyncio as Redis
from sellers.user_profile.schema import ProductSchema

class ProductCache:
    def __init__(self, redis: Redis):
        self.redis = redis

    async def get_products(self) -> list[ProductSchema]:
        async with self.redis as redis:
            products_json = await redis.lrange('products', 0, -1)
            return [ProductSchema.model_validate_json(product.decode('utf-8')) 
                    for product in products_json]

    async def set_products(self, products: list[ProductSchema]):
        products_json = [product.json() for product in products]
        async with self.redis as redis:
            await redis.delete('products')  # очистить старые
            await redis.lpush('products', *products_json)

    async def clear_products_cache(self):
        """Очистить кэш продуктов"""
        async with self.redis as redis:
            await redis.delete('products')