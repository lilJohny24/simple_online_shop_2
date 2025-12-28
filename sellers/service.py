from dataclasses import dataclass

from sellers.repository.cache_product import ProductCache
from sellers.repository.cache_seller import SellerCache
from sellers.repository.seller import SellerRepository
from sellers.schema import DeleteProductSchema, DeleteSellerSchema, ProductCreateSchema, ProductSchema, SellerCreateSchema, SellerSchema

@dataclass
class SellerService:
    seller_repository: SellerRepository
    seller_cache: SellerCache  # Добавь кэш
    product_cache: ProductCache

    async def get_sellers(self) -> list[SellerSchema]:
        # Сначала пробуем получить из кэша
        cached_sellers = await self.seller_cache.get_sellers()
        if cached_sellers:
            print("✅ Данные из кэша")
            return cached_sellers
        
        # Если в кэше нет, получаем из БД и сохраняем в кэш
        print("🔄 Данные из БД, сохраняем в кэш")
        sellers = await self.seller_repository.get_sellers()
        sellers_schema = [SellerSchema.model_validate(seller, from_attributes=True) for seller in sellers]
        
        # Сохраняем в кэш
        await self.seller_cache.set_sellers(sellers_schema)
        
        return sellers_schema

    async def create_seller(self, body: SellerCreateSchema) -> SellerSchema:
        seller_model = await self.seller_repository.create_seller(body)
        created_seller = await self.seller_repository.get_seller(seller_model.id)
        
        # Очищаем кэш при создании нового продавца
        await self.seller_cache.clear_sellers_cache()
        
        return SellerSchema.model_validate(created_seller, from_attributes=True)
    
    async def get_products(self) -> list[ProductSchema]:
        # Сначала пробуем получить из кэша
        cached_products = await self.product_cache.get_products()
        if cached_products:
            print("✅ Продукты из кэша Redis")
            return cached_products
        
        # Если в кэше нет, получаем из БД и сохраняем в кэш
        print("🔄 Продукты из БД, сохраняем в кэш Redis")
        products = await self.seller_repository.get_products()
        products_schema = [ProductSchema.model_validate(product, from_attributes=True) 
                          for product in products]
        
        # Сохраняем в кэш
        await self.product_cache.set_products(products_schema)
        
        return products_schema

    async def publish_product(self, body: ProductCreateSchema) -> ProductSchema:
        product_model = await self.seller_repository.publish_product(body)
        created_product = await self.seller_repository.get_product(product_model.id)
        
        # Очищаем кэш продуктов при добавлении нового
        await self.product_cache.clear_products_cache()
        
        return ProductSchema.model_validate(created_product, from_attributes=True)
    
    async def delete_product(self, product_id: int) -> DeleteProductSchema:
        success = await self.seller_repository.delete_product(product_id)
        
        if success:
            # Очищаем кэш продуктов при удалении
            await self.product_cache.clear_products_cache()
        

    async def delete_seller(self, seller_name: str = None, seller_id: int = None) -> DeleteSellerSchema:
        """
        Удаляет продавца и все его товары
        """
        
        result = await self.seller_repository.delete_seller(
        seller_name=seller_name, 
        seller_id=seller_id
        )
        if result["deleted"]:
            # Очищаем кэши при удалении продавца
            await self.seller_cache.clear_sellers_cache()
            await self.product_cache.clear_products_cache()

        result = await self.seller_repository.delete_seller(
            seller_name=seller_name, 
            seller_id=seller_id
        )
        
        if seller_name:
            identifier = f"'{seller_name}'"
        else:
            identifier = f"с ID {seller_id}"
        
        if result["deleted"]:
            return DeleteSellerSchema(
                message=f"Продавец {identifier} успешно удален. Удалено товаров: {result['deleted_products_count']}",
                deleted=True,
                deleted_products_count=result["deleted_products_count"]
            )
        else:
            return DeleteSellerSchema(
                message=f"Продавец {identifier} не найден",
                deleted=False,
                deleted_products_count=0
            )