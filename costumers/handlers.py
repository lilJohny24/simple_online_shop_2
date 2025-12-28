
from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, status

from costumers.schema import AddProductToBasket, CostumerByProductPromptly, CostumerTopUpSchema, DeleteCostumerSchema, PurchaseBasketSchema, RemoveFromBasketSchema
from costumers.service import CostumerService
from costumers.user_profile.schema import CostumerSchema, ProductSchema, CostumerCreateSchema

from dependency import get_costumer_service


router = APIRouter(prefix='/costumer', tags=['costumer'])


@router.get(
        '/all-costumer',
        response_model=List[CostumerSchema],
        summary='Get costumers',
        description='Return a list of costumers'

)
async def get_costumers(
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]

):
    costumers = await costumer_service.get_costumers()
    return costumers



@router.post(
    '/costumer',
    response_model=CostumerSchema,
    status_code=status.HTTP_201_CREATED,
    summary='Create a new costumer',
    description='Adds a new costumer to the list'
)

async def create_costumer(
    body: CostumerCreateSchema,
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]
):
    costumer = await costumer_service.create_costumer(body)
    return costumer


@router.post(
    '/top-up-balance',
    response_model=CostumerSchema,
    status_code=status.HTTP_200_OK,
    summary='Top up balance',
    description='Top up balance to costumer'
)

async def top_up_balance(
    body: CostumerTopUpSchema,
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]
):
    costumer = await costumer_service.top_up_balance(costumer_name=body.name, amount=body.amount)
    return costumer


@router.post(
    '/by-product-promptly',
    response_model=CostumerSchema,
    status_code=status.HTTP_200_OK,
    summary='by-product-promptly',
    description='by-product-promptly for costumer'
)

async def by_product_promptly(
    body: CostumerByProductPromptly,
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]
):
    costumer = await costumer_service.by_product_promptly(costumer_name=body.costumer_name, product_id=body.product_id)
    return costumer


@router.post(
    '/add-product-to-basket',
    response_model=ProductSchema,
    status_code=status.HTTP_200_OK,
    summary='add-product-to-basket',
    description='add-product-to-basket'
)

async def add_product_to_basket(
    body: AddProductToBasket,
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]
):
    costumer = await costumer_service.add_product_to_basket(costumer_name=body.costumer_name, product_id=body.product_id)
    return costumer


@router.delete(
    '/remove-from-basket',
    response_model=CostumerSchema,
    status_code=status.HTTP_200_OK,
    summary='Remove product from basket',
    description='Remove product from customer basket'
)
async def remove_product_from_basket(
    body: RemoveFromBasketSchema,
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]
):
    try:
        costumer = await costumer_service.remove_product_from_basket(
            costumer_name=body.costumer_name, 
            product_id=body.product_id
        )
        return costumer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при удалении товара из корзины: {str(e)}")
    

@router.post(
    '/purchase-basket',
    response_model=CostumerSchema,
    status_code=status.HTTP_200_OK,
    summary='Purchase all products in basket',
    description='Purchase all products from customer basket with balance check'
)
async def purchase_basket(
    body: PurchaseBasketSchema,
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]
):
    try:
        costumer = await costumer_service.purchase_basket(
            costumer_name=body.costumer_name
        )
        return costumer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при покупке корзины: {str(e)}")
    


@router.delete(
    '/{identifier}',
    response_model=DeleteCostumerSchema,
    status_code=status.HTTP_200_OK,
    summary='Delete costumer',
    description='Delete costumer by name or ID and clear their basket'
)
async def delete_costumer(
    identifier: str,
    costumer_service: Annotated[CostumerService, Depends(get_costumer_service)]
):
    try:
        # Пытаемся определить это имя или ID
        if identifier.isdigit():
            # Если строка состоит только из цифр - это ID
            result = await costumer_service.delete_costumer(costumer_id=int(identifier))
        else:
            # Иначе это имя
            result = await costumer_service.delete_costumer(costumer_name=identifier)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при удалении покупателя: {str(e)}")