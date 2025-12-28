from typing import List, Optional
from pydantic import BaseModel, model_validator

from sellers.schema import ProductSchema

class CostumerSchema(BaseModel):
    id: int
    name: str
    balance: int
    email: Optional[str] = None
    products: List[ProductSchema] = []

    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def check_name_is_not_empty(self):
        if self.name is None or self.name.strip() == '':
            raise ValueError('name must not be empty')
        return self
    

class CostumerCreateSchema(BaseModel):
    #id: int
    name: str


class CostumerTopUpSchema(BaseModel):
    name: str
    amount: int

class CostumerByProductPromptly(BaseModel):
    costumer_name: str
    product_id: int

class AddProductToBasket(BaseModel):
    costumer_name: str
    product_id: int

class RemoveFromBasketSchema(BaseModel):
    costumer_name: str
    product_id: int

class PurchaseBasketSchema(BaseModel):
    costumer_name: str

class DeleteCostumerSchema(BaseModel):
    message: str
    deleted: bool
    # УБЕРИ costumer_name - он не нужен в ответе
    # costumer_name: str

    class Config:
        from_attributes = True


