from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload  # Добавь этот импорт
from sellers.models import Seller, Product
from sellers.schema import ProductCreateSchema, SellerCreateSchema

class SellerRepository:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def get_sellers(self):
        # Загружаем продавцов вместе с товарами
        result = await self.db_session.execute(
            select(Seller).options(selectinload(Seller.products))
        )
        return result.scalars().all()

    async def get_seller(self, seller_id: int) -> Seller | None:
        # Загружаем продавца вместе с товарами
        result = await self.db_session.execute(
            select(Seller)
            .where(Seller.id == seller_id)
            .options(selectinload(Seller.products))
        )
        return result.scalar_one_or_none()

    async def create_seller(self, seller: SellerCreateSchema) -> Seller:
        seller_model = Seller(name=seller.name)
        self.db_session.add(seller_model)
        await self.db_session.commit()
        await self.db_session.refresh(seller_model)
        return seller_model

    async def get_products(self):
        result = await self.db_session.execute(select(Product))
        return result.scalars().all()

    async def get_product(self, product_id: int) -> Product | None:
        result = await self.db_session.execute(select(Product).where(Product.id == product_id))
        return result.scalar_one_or_none()  

    async def publish_product(self, product: ProductCreateSchema) -> Product:
        # Находим продавца по id
        seller_result = await self.db_session.execute(
            select(Seller).where(Seller.id == product.seller_id)
        )
        seller = seller_result.scalar_one_or_none()
        
        if not seller:
            raise ValueError(f"Seller with id {product.seller_id} not found")
        
        # Создаем товар с привязкой к продавцу
        product_model = Product(
            name=product.name, 
            description=product.description, 
            price=product.price,
            seller_id=seller.id  # Автоматическая привязка через ForeignKey
        )
        self.db_session.add(product_model)
        await self.db_session.commit()
        await self.db_session.refresh(product_model)
        
        return product_model
    

    async def delete_product(self, product_id: int) -> bool:
        """
        Удаляет товар из базы данных
        - Убирает товар из корзин всех покупателей
        - Удаляет товар из списка товаров продавца
        - Полностью удаляет товар из базы
        """
        # 1. Получаем товар с информацией о продавце и покупателях
        product_result = await self.db_session.execute(
            select(Product)
            .where(Product.id == product_id)
            .options(selectinload(Product.seller), selectinload(Product.costumer))
        )
        product = product_result.scalar_one_or_none()
        
        if not product:
            return False

        # 2. Сохраняем информацию для сообщения
        product_name = product.name
        seller_name = product.seller.name if product.seller else "Неизвестный продавец"

        # 3. Очищаем корзины покупателей (убираем товар из всех корзин)
        # Если товар находится в корзине какого-то покупателя, убираем его
        if product.costumer_id:
            await self.db_session.execute(
                update(Product)
                .where(Product.id == product_id)
                .values(costumer_id=None)
            )

        # 4. Удаляем сам товар из базы данных
        await self.db_session.execute(
            delete(Product)
            .where(Product.id == product_id)
        )

        await self.db_session.commit()
        
        # Для отладки можно добавить
        print(f"✅ Товар '{product_name}' (ID: {product_id}) удален у продавца '{seller_name}'")
        return True
    

    async def delete_seller(self, seller_name: str = None, seller_id: int = None) -> dict:
        """
        Универсальный метод для удаления продавца по имени или ID
        Удаляет продавца и все его товары
        """
        # Определяем условие поиска
        if seller_name:
            condition = Seller.name == seller_name
            identifier = f"'{seller_name}'"
        elif seller_id:
            condition = Seller.id == seller_id
            identifier = f"с ID {seller_id}"
        else:
            return {"deleted": False, "deleted_products_count": 0}

        # 1. Получаем продавца со всеми его товарами
        seller_result = await self.db_session.execute(
            select(Seller)
            .where(condition)
            .options(selectinload(Seller.products))
        )
        seller = seller_result.scalar_one_or_none()
        
        if not seller:
            return {"deleted": False, "deleted_products_count": 0}

        # 2. Сохраняем информацию для отчета
        seller_id_to_delete = seller.id
        seller_name_to_delete = seller.name
        products_count = len(seller.products)

        # 3. Очищаем корзины покупателей от товаров этого продавца
        if seller.products:
            await self.db_session.execute(
                update(Product)
                .where(Product.seller_id == seller_id_to_delete)
                .values(costumer_id=None)
            )

        # 4. Удаляем все товары продавца из базы данных
        await self.db_session.execute(
            delete(Product)
            .where(Product.seller_id == seller_id_to_delete)
        )

        # 5. Удаляем самого продавца
        await self.db_session.execute(
            delete(Seller)
            .where(Seller.id == seller_id_to_delete)
        )

        await self.db_session.commit()
        
        print(f"✅ Продавец {identifier} удален. Удалено товаров: {products_count}")
        return {
            "deleted": True, 
            "deleted_products_count": products_count,
            "seller_name": seller_name_to_delete
        }
    
    