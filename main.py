from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from infastructure.database.relationships import setup_relationships
from sellers.handlers import router as seller_router
from costumers.handlers import router as costumer_router
from costumers.user_profile.handlers import router as costumer_user_profile_router
from costumers.auth.handlers import router as costumer_auth_router 
from sellers.user_profile.handlers import router as seller_user_profile_router
from sellers.auth.handlers import router as seller_auth_router 

app = FastAPI(title="Online Shop API")

@app.on_event("startup")
async def startup_event():
    setup_relationships()
    
    from infastructure.database.database import Base, engine
    from sellers.models import Product
    #from costumers.models import Costumer
    from costumers.user_profile.models import CostumerProfile
    from sellers.user_profile.models import SellerProfile
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# ДОБАВЬТЕ ЭТИ 2 ENDPOINT ДЛЯ РЕДИРЕКТОВ ОТ GOOGLE/YANDEX
@app.get("/auth/google")
async def google_auth_redirect(request: Request):
    """Обрабатывает редирект от Google"""
    code = request.query_params.get("code")
    state = request.query_params.get("state", "")
    
    if not code:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Code not provided")
    
    # Определяем куда редиректить по state
    if state == "seller":
        return RedirectResponse(url=f"/seller/auth/google?code={code}")
    elif state == "costumer":
        return RedirectResponse(url=f"/costumer/auth/google?code={code}")
    else:
        # По умолчанию - seller
        return RedirectResponse(url=f"/seller/auth/google?code={code}")

@app.get("/auth/yandex")
async def yandex_auth_redirect(request: Request):
    """Обрабатывает редирект от Yandex"""
    code = request.query_params.get("code")
    state = request.query_params.get("state", "")
    
    if not code:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Code not provided")
    
    # Определяем куда редиректить по state
    if state == "seller":
        return RedirectResponse(url=f"/seller/auth/yandex?code={code}")
    elif state == "costumer":
        return RedirectResponse(url=f"/costumer/auth/yandex?code={code}")
    else:
        # По умолчанию - seller
        return RedirectResponse(url=f"/seller/auth/yandex?code={code}")

# Подключаем роутеры
app.include_router(seller_router)
app.include_router(costumer_router)
app.include_router(costumer_auth_router)
app.include_router(costumer_user_profile_router)
app.include_router(seller_auth_router)
app.include_router(seller_user_profile_router)

@app.get("/")
async def root():
    return {"message": "Online Shop API"}