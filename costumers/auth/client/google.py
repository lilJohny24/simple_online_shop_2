from dataclasses import dataclass
import httpx
from costumers.auth.schema import GoogleUserData
from settings import Settings
from urllib.parse import unquote  # Добавьте для декодирования


@dataclass
class GoogleClient:
    settings: Settings

    async def get_user_info(self, code: str) -> GoogleUserData:
        # Декодируем код если он закодирован
        decoded_code = self._decode_url(code)
        print(f"Original code: {code}")
        print(f"Decoded code: {decoded_code}")
        
        access_token = await self._get_access_token(code=decoded_code)
        
        # Проверяем, что access_token - строка, а не ошибка
        if isinstance(access_token, dict) and "error" in access_token:
            raise ValueError(f"Failed to get access token: {access_token}")
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                'https://www.googleapis.com/oauth2/v1/userinfo',
                headers={'Authorization': f'Bearer {access_token}'}
            )
            
            print(f"User info status: {response.status_code}")
            print(f"User info response: {response.text}")
            
            if response.status_code != 200:
                raise ValueError(f"Google API error: {response.text}")
        
        return GoogleUserData(**response.json(), access_token=access_token)

    def _decode_url(self, code: str) -> str:
        """Декодирует URL-encoded строку."""
        from urllib.parse import unquote
        decoded = code
        # Декодируем пока есть закодированные символы
        while '%' in decoded:
            new_decoded = unquote(decoded)
            if new_decoded == decoded:  # Если больше не меняется
                break
            decoded = new_decoded
        return decoded

    async def _get_access_token(self, code: str) -> str:
        data = {
            'code': code,
            'client_id': self.settings.GOOGLE_CLIENT_ID,
            'client_secret': self.settings.GOOGLE_SECRET_KEY,
            'redirect_uri': self.settings.GOOGLE_REDIRECT_URI_COSTUMER,
            'grant_type': 'authorization_code'
        }
    
        print(f"Request data (code hidden): {{...}}")
        print(f"Code length: {len(code)}, first 20 chars: {code[:20]}...")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(self.settings.GOOGLE_TOKEN_URL, data=data)
    
            print(f"Status: {response.status_code}")
            print(f"Text: {response.text[:200]}...")  # Только первые 200 символов
        
        # Обрабатываем ошибки
        if response.status_code != 200:
            error_msg = f"Google token error {response.status_code}"
            try:
                error_json = response.json() 
                error_msg += f": {error_json}"
            except:
                error_msg += f": {response.text}"
            raise ValueError(error_msg)
        
        try:
            result = response.json()
            access_token = result.get("access_token")
            if not access_token:
                raise ValueError(f"No access_token in response: {result}")
            
            print(f"Got access_token (first 50 chars): {access_token[:50]}...")
            return access_token
            
        except Exception as e:
            raise ValueError(f"JSON parse error: {e}, Response: {response.text}")