from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException

from dependency import get_auth_c_service, get_current_costumer
from costumers.user_profile.schema import CostumerLoginResponseSchema, CostumerLoginRequestSchema, CostumerCreateSchema, CostumerLoginSchema
from costumers.user_profile.service import UserService

router = APIRouter(prefix='/user', tags=['user'])

@router.post('', response_model=CostumerLoginSchema)
async def create_costumer(
    body: CostumerLoginRequestSchema, 
    user_service: Annotated[UserService, Depends(get_auth_c_service)]
):
    return await user_service.create_costumer(body.username, body.password)

@router.get(
    '/me',
    summary='Get current user profile',
    description='Get detailed information about current user (requires authentication)'
)
async def get_current_costumer_profile(
    current_user: Annotated[dict, Depends(get_current_costumer)],
    user_service: Annotated[UserService, Depends(get_auth_c_service)]
):
    user = await user_service.user_repository.get_costumer(current_user["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "name": user.name
    }