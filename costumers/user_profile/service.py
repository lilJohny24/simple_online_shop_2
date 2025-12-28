from dataclasses import dataclass


from costumers.user_profile.repository import UserRepository
from costumers.user_profile.schema import CostumerCreateSchema, CostumerLoginSchema
from costumers.auth.service import AuthService

@dataclass
class UserService:
    user_repository: 'UserRepository'
    auth_service: 'AuthService'

    async def create_costumer(self, username: str, password: str) -> CostumerLoginSchema:
        # Создаем объект UserCreateSchema
        user_data = CostumerCreateSchema(
            username=username,
            password=password
        )
        user = await self.user_repository.create_costumer(user_data)
        access_token = self.auth_service.generate_access_token(user_id=user.id)
        return CostumerLoginSchema(
            user_id=user.id,
            access_token=access_token
        )