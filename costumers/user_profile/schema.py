from typing import List, Optional
from pydantic import BaseModel, model_validator

from sellers.schema import ProductSchema

class CostumerLoginSchema(BaseModel):
    user_id: int  # Изменил str на int
    access_token: str

class CostumerCreateSchema(BaseModel):
    username: str | None = None
    password: str | None = None
    email: str | None = None
    name: str | None = None
    google_access_token: str | None = None
    yandex_access_token: str | None = None
    balance: int | None = None

# Схема для ЗАПРОСА (что клиент отправляет)
class CostumerLoginRequestSchema(BaseModel):
    username: str
    password: str

# Схема для ОТВЕТА (что сервер возвращает)
class CostumerLoginResponseSchema(BaseModel):
    user_id: int
    access_token: str


class CostumerSchema(BaseModel):
    id: int
    name: Optional[str] = None
    email: Optional[str] = None
    balance: int = 0
    products: List[ProductSchema] = []

    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def check_name_is_not_empty(self):
        # Если name есть и не None, проверяем что оно не пустое
        if self.name is not None and self.name.strip() == '':
            # Если строка пустая или содержит только пробелы, устанавливаем в None
            self.name = None
        return self
    
class ProductSchema(BaseModel):
    id: int
    name: str
    description: str
    price: int
    amount_of_seller: int 
    seller_id: int  # Обязательный ID продавца

    class Config:
        from_attributes = True

    @model_validator(mode='after')
    def chech_name_is_not_empty(self):
        if self.name is None or self.name.strip() == "":
            raise ValueError('name must not be empty')
        return self

class ProductCreateSchema(BaseModel):
    name: str
    description: str
    price: int
    seller_id: int