import asyncio
from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, status

from dependency import get_seller_service
from sellers.schema import DeleteProductSchema, DeleteSellerSchema
from sellers.service import SellerService
from sellers.user_profile.schema import ProductCreateSchema, ProductSchema, SellerCreateSchema, SellerSchema

router = APIRouter(prefix='/seller', tags=['seller'])



@router.get(
        '/all-sellers',
        response_model=List[SellerSchema],
        summary='Get sellers',
        description='Returns a list of sellers'
)
async def get_sellers(
    seller_service: Annotated[SellerService, Depends(get_seller_service)],

):
    sellers = await seller_service.get_sellers()
    return sellers


@router.post(
    '/seller',
    response_model=SellerSchema,
    status_code=status.HTTP_201_CREATED,
    summary='Create a neww seller',
    description='Adds a new seller to the list'
)
async def create_seller(
    body: SellerCreateSchema,
    seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    seller = await seller_service.create_seller(body)
    return seller 


@router.get(
        '/all-products',
        response_model=List[ProductSchema],
        summary='Get all product',
        description='Returns a list of product'
)
async def get_products(
    seller_service: Annotated[SellerService, Depends(get_seller_service)],

):
    products = await seller_service.get_products()
    return products



@router.post(
    '/publish-product',
    response_model=ProductSchema,
    status_code=status.HTTP_200_OK,
    summary = 'Publish product',
    description = 'Publish new product'
)
async def publish_product(
    body: ProductCreateSchema,
    seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    product = await seller_service.publish_product(body)
    return product


@router.delete(
    '/product/{product_id}',
    response_model=DeleteProductSchema,
    status_code=status.HTTP_200_OK,
    summary='Delete product',
    description='Delete product from database and remove from all customer baskets'
)
async def delete_product(
    product_id: int,
    seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    try:
        result = await seller_service.delete_product(product_id=product_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при удалении товара: {str(e)}")
    



@router.delete(
    '/{identifier}',
    response_model=DeleteSellerSchema,
    status_code=status.HTTP_200_OK,
    summary='Delete seller by name or ID',
    description='Delete seller by name or ID and all their products from database and customer baskets'
)
async def delete_seller(
    identifier: str,
    seller_service: Annotated[SellerService, Depends(get_seller_service)]
):
    """
    Универсальный эндпоинт для удаления продавца по имени или ID
    """
    try:
        # Пытаемся определить это имя или ID
        if identifier.isdigit():
            result = await seller_service.delete_seller(seller_id=int(identifier))
        else:
            result = await seller_service.delete_seller(seller_name=identifier)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при удалении продавца: {str(e)}")