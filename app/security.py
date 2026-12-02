import secrets

from cryptography.fernet import Fernet

from app.config import SecuritySettings


class SecurityService:
    def __init__(self, settings: SecuritySettings):
        self.__settings = settings
        self.__fernet = Fernet(settings.encryption_key.get_secret_value().encode())

    def generate_secret_id(self) -> str:
        return secrets.token_urlsafe(self.__settings.token_bytes)

    def encrypt(self, text: str) -> str:
        return self.__fernet.encrypt(text.encode()).decode()
