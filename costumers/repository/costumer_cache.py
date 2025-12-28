from redis import asyncio as Redis 
from costumers.user_profile.schema import CostumerSchema


class CostumerCache:
    def __init__(self, redis: Redis):
        self.redis = redis

    async def get_costumers(self) -> list[CostumerSchema]:
        async with self.redis as redis:
            costumer_json = await redis.lrange('costumers', 0, -1)
            return [CostumerSchema.model_validate_json(costumer.decode('utf-8')) for costumer in costumer_json]

    async def set_costumers(self, costumers: list[CostumerSchema]):
        costumer_json = [costumer.json() for costumer in costumers]
        async with self.redis as redis:
            await redis.lpush('costumers', *costumer_json)           

    async def clear_costumers_cache(self):
        """Очистить кэш покупателя"""
        async with self.redis as redis:
            await redis.delete('costumers')