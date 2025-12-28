from pydantic import BaseModel, model_validator
from typing import List, Optional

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


class DeleteProductSchema(BaseModel):
    product_id: int

class DeleteProductSchema(BaseModel):
    message: str
    deleted: bool

    class Config:
        from_attributes = True


class DeleteSellerSchema(BaseModel):
    seller_name: str

class DeleteSellerSchema(BaseModel):
    message: str
    deleted: bool
    deleted_products_count: int = 0

    class Config:
        from_attributes = True