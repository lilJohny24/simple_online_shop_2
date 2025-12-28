from pydantic import BaseModel, Field

class GoogleUserData(BaseModel):
    id: int
    email: str
    verified_email: bool
    name: str
    access_token: str


class YandexUserData(BaseModel):
    id: int
    login: str
    name: str = Field(alias='real_name')
    default_email: str
    access_token: str


class CostumerLoginSchema(BaseModel):
    user_id: int  # Изменил str на int
    access_token: str

# Схема для ЗАПРОСА (что клиент отправляет)
class CostumerLoginRequestSchema(BaseModel):
    username: str
    password: str

# Схема для ОТВЕТА (что сервер возвращает)
class CostumerLoginResponseSchema(BaseModel):
    user_id: int
    access_token: str