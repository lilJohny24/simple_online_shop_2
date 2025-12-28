from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse

# ИСПРАВЛЕНО: используем get_auth_seller_service для AuthService
from dependency import get_auth_seller_service, get_current_seller
from sellers.auth.schema import SellerLoginRequestSchema, SellerLoginResponseSchema
from sellers.user_profile.schema import SellerLoginSchema, SellerCreateSchema
from sellers.auth.service import AuthService  # Добавьте этот импорт если его нет
from exceptions import UserNotFoundException, UserNotCorrectPasswordException

router = APIRouter(prefix='/seller/auth', tags=['auth'])

@router.post(
    '/login',
    response_model=SellerLoginResponseSchema,
    responses={
        401: {"description": "Invalid credentials"},
        404: {"description": "User not found"}
    }
)
async def login(
    body: SellerLoginRequestSchema,
    # ИСПРАВЛЕНО: используем get_auth_seller_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_seller_service)]
):
    try:
        return await auth_service.login(body.username, body.password)
    except UserNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    except UserNotCorrectPasswordException:
        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )
    

@router.get(
    '/login/google',
    response_class=RedirectResponse
)
async def google_login(
    # ИСПРАВЛЕНО: используем get_auth_seller_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_seller_service)]
):
    redirect_url = auth_service.get_google_redirect_url()
    return RedirectResponse(redirect_url)


@router.get(
    '/google',
    response_model=SellerLoginSchema 
)
async def google_auth(
    # ИСПРАВЛЕНО: используем get_auth_seller_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_seller_service)],
    code: str
):
    return await auth_service.google_auth(code=code)


@router.get(
    '/login/yandex',
    response_class=RedirectResponse
)
async def yandex_login(
    # ИСПРАВЛЕНО: используем get_auth_seller_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_seller_service)]
):
    redirect_url = auth_service.get_yandex_redirect_url()
    return RedirectResponse(redirect_url)


@router.get(
    '/yandex',
    response_model=SellerLoginSchema 
)
async def yandex_auth(
    # ИСПРАВЛЕНО: используем get_auth_seller_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_seller_service)],
    code: str
):
    return await auth_service.yandex_auth(code=code)

@router.get(
    '/verify',
    summary='Verify token',
    description='Verify if the access token is valid'
)
async def verify_token(current_user: Annotated[dict, Depends(get_current_seller)]):
    return {
        "valid": True,
        "user_id": current_user["user_id"],
        "message": "Token is valid"
    }

@router.get(
    '/me',
    summary='Get current user info',
    description='Get information about currently authenticated user'
)
async def get_me(
    current_user: Annotated[dict, Depends(get_current_seller)],
    # ИСПРАВЛЕНО: используем get_auth_seller_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_seller_service)]
):
    user = await auth_service.user_repository.get_seller(current_user["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": user.id,
        "email": user.email,
        "name": user.name,
        "username": user.username
    }


