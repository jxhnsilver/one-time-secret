import secrets

from cryptography.fernet import Fernet

from app.config import SecuritySettings


class SecurityService:
    def __init__(self, settings: SecuritySettings):
        self.__token_bytes = settings.token_bytes
        self.__fernet = Fernet(settings.encryption_key.get_secret_value().encode())

    def generate_secret_id(self) -> str:
        return secrets.token_urlsafe(self.__token_bytes)

    def encrypt(self, text: str) -> str:
        return self.__fernet.encrypt(text.encode()).decode()

    def decrypt(self, encrypted_text: str) -> str:
        return self.__fernet.decrypt(encrypted_text.encode()).decode()
