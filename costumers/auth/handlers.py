from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from typing import Annotated

# ИСПРАВЛЕНО: используем get_auth_costumer_service для AuthService
from dependency import get_auth_costumer_service, get_current_costumer
from costumers.auth.schema import CostumerLoginRequestSchema, CostumerLoginResponseSchema, CostumerLoginSchema
from costumers.user_profile.schema import CostumerLoginSchema, CostumerCreateSchema
from costumers.auth.service import AuthService
from exceptions import UserNotFoundException, UserNotCorrectPasswordException

router = APIRouter(prefix='/costumer/auth', tags=['auth'])

@router.post(
    '/login',
    response_model=CostumerLoginResponseSchema,
    responses={
        401: {"description": "Invalid credentials"},
        404: {"description": "User not found"}
    }
)
async def login(
    body: CostumerLoginRequestSchema,
    # ИСПРАВЛЕНО: используем get_auth_costumer_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_costumer_service)]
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
    # ИСПРАВЛЕНО: используем get_auth_costumer_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_costumer_service)]
):
    redirect_url = auth_service.get_google_redirect_url()
    return RedirectResponse(redirect_url)


@router.get(
    '/google',
    response_model=CostumerLoginSchema 
)
async def google_auth(
    # ИСПРАВЛЕНО: используем get_auth_costumer_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_costumer_service)],
    code: str
):
    return await auth_service.google_auth(code=code)


@router.get(
    '/login/yandex',
    response_class=RedirectResponse
)
async def yandex_login(
    # ИСПРАВЛЕНО: используем get_auth_costumer_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_costumer_service)]
):
    redirect_url = auth_service.get_yandex_redirect_url()
    return RedirectResponse(redirect_url)


@router.get(
    '/yandex',
    response_model=CostumerLoginSchema 
)
async def yandex_auth(
    # ИСПРАВЛЕНО: используем get_auth_costumer_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_costumer_service)],
    code: str
):
    return await auth_service.yandex_auth(code=code)

@router.get(
    '/verify',
    summary='Verify token',
    description='Verify if the access token is valid'
)
async def verify_token(current_user: Annotated[dict, Depends(get_current_costumer)]):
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
    current_user: Annotated[dict, Depends(get_current_costumer)],
    # ИСПРАВЛЕНО: используем get_auth_costumer_service для AuthService
    auth_service: Annotated[AuthService, Depends(get_auth_costumer_service)]
):
    user = await auth_service.user_repository.get_costumer(current_user["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": user.id,
        "email": user.email,
        "name": user.name,
        "username": user.username
    }

