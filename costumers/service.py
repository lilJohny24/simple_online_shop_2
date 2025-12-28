from dataclasses import dataclass

from costumers.repository.costumer import CostumerRepository
from costumers.repository.costumer_cache import CostumerCache
#from costumers.schema import CostumerByProductPromptly, CostumerCreateSchema, ProductSchema
from costumers.user_profile.schema import CostumerSchema, CostumerCreateSchema, ProductSchema

@dataclass 
class CostumerService:
    costumer_repository: CostumerRepository
    costumer_cache: CostumerCache

    async def get_costumers(self) -> list[CostumerSchema]:
        # Сначала пробуем получить из кэша
        #cached_costumers = await self.costumer_cache.get_costumers()
        #if cached_costumers:
            #print("✅ Данные из кэша")
           # return cached_costumers
        
        # Если в кэше нет, получаем из БД и сохраняем в кэш
        print("🔄 Данные из БД, сохраняем в кэш")
        costumers = await self.costumer_repository.get_costumers()
        costumers_schema = [CostumerSchema.model_validate(costumer, from_attributes=True) for costumer in costumers]
        
        # Сохраняем в кэш
        #await self.costumer_cache.set_costumers(costumers_schema)
        
        return costumers_schema

    async def create_costumers(self, body: CostumerCreateSchema) -> CostumerSchema:
        costumer_model = await self.costumer_repository.create_costumer(body)
        created_costumers = await self.costumer_repository.get_costumer(costumer_model.id)
        
        # Очищаем кэш при создании нового продавца
        await self.costumer_cache.clear_costumers_cache()
        
        return CostumerSchema.model_validate(created_costumers, from_attributes=True)
    
    async def top_up_balance(self, costumer_name: str, amount: int) -> CostumerSchema:
        balance = await self.costumer_repository.top_up_balance(costumer_name=costumer_name, amount=amount)
        return balance
    
    async def by_product_promptly(self, costumer_name: str, product_id: int) -> CostumerSchema:  # ИЗМЕНИ СИГНАТУРУ
        # Вызываем метод репозитория для покупки товара
        updated_costumer = await self.costumer_repository.by_product_promptly(
            costumer_name=costumer_name, 
            product_id=product_id
        )
        # Возвращаем обновленного покупателя в формате схемы
        return CostumerSchema.model_validate(updated_costumer, from_attributes=True)
    

    async def add_product_to_basket(self, product_id: int, costumer_name: str) -> ProductSchema:
        updated_product = await  self.costumer_repository.add_product_to_basket(
            product_id=product_id,
            costumer_name=costumer_name
        )
        return ProductSchema.model_validate(updated_product, from_attributes=True)  # Преобразуй в ProductSchema
    

    async def remove_product_from_basket(self, costumer_name: str, product_id: int) -> CostumerSchema:
        """
        Удаляет товар из корзины покупателя и возвращает обновленного покупателя
        """
        updated_costumer = await self.costumer_repository.remove_product_from_basket(
            costumer_name=costumer_name, 
            product_id=product_id
        )
        return CostumerSchema.model_validate(updated_costumer, from_attributes=True)
    

    async def purchase_basket(self, costumer_name: str) -> CostumerSchema:
        """
        Покупает все товары в корзине покупателя
        """
        updated_costumer = await self.costumer_repository.purchase_basket(
            costumer_name=costumer_name
        )
        return CostumerSchema.model_validate(updated_costumer, from_attributes=True)


    async def delete_costumer(self, costumer_name: str = None, costumer_id: int = None) -> dict:
        """
        Удаляет покупателя по имени или ID
        """
        success = await self.costumer_repository.delete_costumer(
            costumer_name=costumer_name, 
            costumer_id=costumer_id
        )
        
        if costumer_name:
            identifier = costumer_name
        else:
            identifier = f"с ID {costumer_id}"
            
        if success:
            return {
                "message": f"Покупатель {identifier} успешно удален",
                "deleted": True
            }
        else:
            return {
                "message": f"Покупатель {identifier} не найден",
                "deleted": False
            }
        
    
    
