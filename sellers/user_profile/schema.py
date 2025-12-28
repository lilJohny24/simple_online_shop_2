from typing import List, Optional
from pydantic import BaseModel, model_validator

class SellerLoginSchema(BaseModel):
    user_id: int  # Изменил str на int
    access_token: str

class SellerCreateSchema(BaseModel):
    username: str | None = None
    password: str | None = None
    email: str | None = None
    name: str | None = None
    google_access_token: str | None = None
    yandex_access_token: str | None = None

# Схема для ЗАПРОСА (что клиент отправляет)
class SellerLoginRequestSchema(BaseModel):
    username: str
    password: str

# Схема для ОТВЕТА (что сервер возвращает)
class SellerLoginResponseSchema(BaseModel):
    user_id: int
    access_token: str


class SellerSchema(BaseModel):
    id: int
    name: str
    balance: int
    email: Optional[str] = None
    products: List['ProductSchema'] = []  # Теперь показываем товары

    class Config:
        from_attributes = True

    @model_validator(mode='after')
    def check_name_is_not_empty(self):
        if self.name is None or self.name.strip() == "":
            raise ValueError('name must not be empty') 
        return self

class SellerCreateSchema(BaseModel):
    name: str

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
    seller_id: int  # Обязательный ID продавца при создании