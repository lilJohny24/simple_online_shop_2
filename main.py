from fastapi import FastAPI
from infastructure.database.relationships import setup_relationships
from sellers.handlers import router as seller_router
from costumers.handlers import router as costumer_router

app = FastAPI(title="Online Shop API")

@app.on_event("startup")
async def startup_event():
    # Настраиваем связи между моделями
    setup_relationships()
    
    # Создаем таблицы если их нет
    from infastructure.database.database import Base, engine
    from sellers.models import Seller, Product
    from costumers.models import Costumer
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(seller_router)
app.include_router(costumer_router)

@app.get("/")
async def root():
    return {"message": "Online Shop API"}