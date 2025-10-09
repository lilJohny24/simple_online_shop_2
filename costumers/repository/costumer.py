from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from costumers.models import Costumer
from costumers.schema import CostumerCreateSchema
from sellers.models import Product
from sellers.models import Seller



class CostumerRepository:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session


    async def get_costumers(self):
        # Загружаем покупателей вместе с их товарами
        result = await self.db_session.execute(
            select(Costumer).options(selectinload(Costumer.products))
        )
        return result.scalars().all()

    async def get_costumer(self, costumer_id: int) -> Costumer | None:
        # Загружаем покупателя вместе с товарами
        result = await self.db_session.execute(
            select(Costumer)
            .where(Costumer.id == costumer_id)
            .options(selectinload(Costumer.products))
        )
        return result.scalar_one_or_none()


    async def create_costumer(self, costumer: CostumerCreateSchema) -> Costumer:
        costumer_model = Costumer(name=costumer.name)
        self.db_session.add(costumer_model)
        await self.db_session.commit()
        await self.db_session.refresh(costumer_model)
        return costumer_model
    
    
    async def top_up_balance(self, costumer_name: str, amount: int) -> Costumer:
        result = await self.db_session.execute(
            select(Costumer).where(Costumer.name == costumer_name)
        )
        costumer = result.scalar_one_or_none()
        
        if not costumer:
            raise ValueError(f"Customer with name {costumer_name} not found")
        
        # Увеличиваем баланс
        costumer.balance += amount
        # Сохраняем изменения
        await self.db_session.commit()
        await self.db_session.refresh(costumer)
        return costumer
    
    
    async def by_product_promptly(self, costumer_name: str, product_id: int) -> Costumer:
        # 1. Получаем количество товара
        amount_of_sellers = await self.db_session.execute(
            select(Product.amount_of_seller).where(Product.id == product_id)
        )
        amount_of_sellers_result = amount_of_sellers.scalar_one_or_none()
        
        # 2. Получаем баланс покупателя
        balance_of_costumer = await self.db_session.execute(
            select(Costumer.balance).where(Costumer.name == costumer_name)
        )
        balance_of_costumer_result = balance_of_costumer.scalar_one_or_none()

        # 3. Получаем товар чтобы узнать seller_id
        product_result = await self.db_session.execute(
            select(Product).where(Product.id == product_id)
        )
        product_obj = product_result.scalar_one_or_none()

        if not product_obj:
            raise ValueError("Товар не найден")
        
        # 4. Получаем баланс продавца
        balance_of_seller = await self.db_session.execute(
            select(Seller.balance).where(Seller.id == product_obj.seller_id)
        )
        balance_of_seller_result = balance_of_seller.scalar_one_or_none()

        # 5. Получаем цену товара
        product_price = await self.db_session.execute(
            select(Product.price).where(Product.id == product_id)
        )
        product_price_result = product_price.scalar_one_or_none()

        # 6. Проверяем условия
        if (balance_of_costumer_result is not None and 
            balance_of_costumer_result >= product_price_result and
            amount_of_sellers_result > 0):  # Добавляем проверку наличия товара
            
            # 7. Обновляем данные
                

            await self.db_session.execute(
                update(Product)
                .where(Product.id == product_id)
                .values(amount_of_seller=Product.amount_of_seller + 1)  
            )
            
            # Увеличиваем баланс продавца
            await self.db_session.execute(
                update(Seller)
                .where(Seller.id == product_obj.seller_id)
                .values(balance=Seller.balance + product_price_result)
            )
            
            # Уменьшаем баланс покупателя
            await self.db_session.execute(
                update(Costumer)
                .where(Costumer.name == costumer_name)
                .values(balance=Costumer.balance - product_price_result)
            )

            await self.db_session.commit()
            
            # Получаем обновленного покупателя с ЗАГРУЖЕННЫМИ товарами
            updated_costumer_result = await self.db_session.execute(
                select(Costumer)
                .where(Costumer.name == costumer_name)
                .options(selectinload(Costumer.products))  # ВАЖНО: добавляем загрузку товаров
            )
            updated_costumer = updated_costumer_result.scalar_one_or_none()
            
            if not updated_costumer:
                raise ValueError("Покупатель не найден после обновления")
            
            return updated_costumer
        else:
            if amount_of_sellers_result <= 0:
                raise ValueError('Товара нет в наличии')
            else:
                raise ValueError('Недостаточно средств')
        
    
    async def add_product_to_basket(self, product_id: int, costumer_name: str):
    # Получаем товар
        product_result = await self.db_session.execute(
            select(Product).where(Product.id == product_id)
        )
        product_obj = product_result.scalar_one_or_none()

        # Получаем покупателя
        costumer_result = await self.db_session.execute(
            select(Costumer).where(Costumer.name == costumer_name)
        )
        costumer_obj = costumer_result.scalar_one_or_none()

        if not product_obj:
            raise ValueError(f'Product with id {product_id} is not found')
        
        if not costumer_obj:
            raise ValueError(f'Costumer with name {costumer_name} is not found')

        # Обновляем товар, добавляя связь с покупателем
        await self.db_session.execute(
            update(Product)
            .where(Product.id == product_id)
            .values(costumer_id=costumer_obj.id)
        )
        
        await self.db_session.commit()
        
        # Получаем обновленный товар
        updated_product_result = await self.db_session.execute(
            select(Product).where(Product.id == product_id)
        )
        updated_product = updated_product_result.scalar_one_or_none()
        
        return updated_product
    

    async def remove_product_from_basket(self, costumer_name: str, product_id: int) -> Costumer:
        """
        Удаляет товар из корзины покупателя
        """
        # 1. Получаем покупателя
        costumer_result = await self.db_session.execute(
            select(Costumer).where(Costumer.name == costumer_name)
        )
        costumer = costumer_result.scalar_one_or_none()
        
        if not costumer:
            raise ValueError(f"Покупатель с именем {costumer_name} не найден")

        # 2. Получаем товар
        product_result = await self.db_session.execute(
            select(Product).where(Product.id == product_id)
        )
        product = product_result.scalar_one_or_none()
        
        if not product:
            raise ValueError(f"Товар с ID {product_id} не найден")

        # 3. Проверяем что товар действительно в корзине этого покупателя
        if product.costumer_id != costumer.id:
            raise ValueError(f"Товар с ID {product_id} не находится в корзине покупателя {costumer_name}")

        # 4. Убираем связь с покупателем (устанавливаем costumer_id в NULL)
        await self.db_session.execute(
            update(Product)
            .where(Product.id == product_id)
            .values(costumer_id=None)
        )

        await self.db_session.commit()

        # 5. Получаем обновленного покупателя с товарами
        updated_costumer_result = await self.db_session.execute(
            select(Costumer)
            .where(Costumer.name == costumer_name)
            .options(selectinload(Costumer.products))
        )
        updated_costumer = updated_costumer_result.scalar_one_or_none()
        
        return updated_costumer
    

    async def purchase_basket(self, costumer_name: str) -> Costumer:
        """
        Покупает все товары в корзине покупателя
        """
        # 1. Получаем покупателя с его товарами в корзине
        costumer_result = await self.db_session.execute(
            select(Costumer)
            .where(Costumer.name == costumer_name)
            .options(selectinload(Costumer.products))
        )
        costumer = costumer_result.scalar_one_or_none()
        
        if not costumer:
            raise ValueError(f"Покупатель с именем {costumer_name} не найден")

        # 2. Проверяем что корзина не пуста
        if not costumer.products:
            raise ValueError("Корзина пуста")

        # 3. Рассчитываем общую стоимость корзины
        total_cost = sum(product.price for product in costumer.products)

        # 4. Проверяем достаточно ли средств у покупателя
        if costumer.balance < total_cost:
            raise ValueError(f"Недостаточно средств. Нужно: {total_cost}, доступно: {costumer.balance}")

        # 5. Обрабатываем каждый товар в корзине
        for product in costumer.products:
            # Проверяем что товар есть в наличии
            if product.amount_of_seller <= 0:
                raise ValueError(f"Товар '{product.name}' отсутствует в наличии")

            # Уменьшаем количество товара у продавца
            await self.db_session.execute(
                update(Product)
                .where(Product.id == product.id)
                .values(amount_of_seller=Product.amount_of_seller - 1)
            )

            # Увеличиваем баланс продавца
            await self.db_session.execute(
                update(Seller)
                .where(Seller.id == product.seller_id)
                .values(balance=Seller.balance + product.price)
            )

        # 6. Списываем общую стоимость с баланса покупателя
        await self.db_session.execute(
            update(Costumer)
            .where(Costumer.name == costumer_name)
            .values(balance=Costumer.balance - total_cost)
        )

        # 7. Очищаем корзину (убираем все товары из корзины)
        await self.db_session.execute(
            update(Product)
            .where(Product.costumer_id == costumer.id)
            .values(costumer_id=None)
        )

        await self.db_session.commit()

        # 8. Получаем обновленного покупателя (корзина должна быть пустой)
        updated_costumer_result = await self.db_session.execute(
            select(Costumer)
            .where(Costumer.name == costumer_name)
            .options(selectinload(Costumer.products))
        )
        updated_costumer = updated_costumer_result.scalar_one_or_none()
        
        return updated_costumer 
    

    async def delete_costumer(self, costumer_name: str = None, costumer_id: int = None) -> bool:
        """
        Удаляет покупателя по имени или ID и очищает его корзину
        """
        # Определяем условие поиска
        if costumer_name:
            condition = Costumer.name == costumer_name
        elif costumer_id:
            condition = Costumer.id == costumer_id
        else:
            return False

        # 1. Получаем покупателя с его товарами в корзине
        costumer_result = await self.db_session.execute(
            select(Costumer)
            .where(condition)
            .options(selectinload(Costumer.products))
        )
        costumer = costumer_result.scalar_one_or_none()
        
        if not costumer:
            return False

        # 2. Очищаем корзину (убираем все товары из корзины покупателя)
        if costumer.products:
            await self.db_session.execute(
                update(Product)
                .where(Product.costumer_id == costumer.id)
                .values(costumer_id=None)
            )

        # 3. Удаляем самого покупателя
        await self.db_session.execute(
            delete(Costumer)
            .where(Costumer.id == costumer.id)
        )

        await self.db_session.commit()
        return True
    

    