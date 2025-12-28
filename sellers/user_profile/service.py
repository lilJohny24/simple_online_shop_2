
from dataclasses import dataclass
from sellers.user_profile.repository import UserRepository
from sellers.user_profile.schema import SellerCreateSchema, SellerLoginSchema
from sellers.auth.service import AuthService


@dataclass
class UserService:
    user_repository: 'UserRepository'
    auth_service: 'AuthService'


    async def create_user(self, username: str, password: str) -> SellerLoginSchema:
        # Создаем объект UserCreateSchema
        user_data = SellerCreateSchema(
            username=username,
            password=password
        )
        user = await self.user_repository.create_seller(user_data)
        access_token = self.auth_service.generate_access_token(user_id=user.id)
        return SellerLoginSchema(
            user_id=user.id,  # Убедитесь что user_id int, а не str
            access_token=access_token
        )