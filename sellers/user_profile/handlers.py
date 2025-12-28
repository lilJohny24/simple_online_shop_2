from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException

from dependency import get_auth_s_service, get_current_seller
from sellers.auth.schema import SellerLoginRequestSchema
from sellers.user_profile.schema import SellerLoginSchema, SellerCreateSchema
from sellers.user_profile.service import UserService

router = APIRouter(prefix='/user', tags=['user'])

@router.post('', response_model=SellerLoginSchema)
async def create_user(
    body: SellerLoginRequestSchema, 
    user_service: Annotated[UserService, Depends(get_auth_s_service)]
):
    return await user_service.create_user(body.username, body.password)

@router.get(
    '/me',
    summary='Get current user profile',
    description='Get detailed information about current user (requires authentication)'
)
async def get_current_seller_profile(
    current_user: Annotated[dict, Depends(get_current_seller)],
    user_service: Annotated[UserService, Depends(get_auth_s_service)]
):
    user = await user_service.user_repository.get_seller(current_user["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "name": user.name
    }