import hashlib
import hmac
import secrets

import bcrypt
from cryptography.fernet import Fernet

from app.config import SecuritySettings


class SecurityService:
    def __init__(self, settings: SecuritySettings):
        self._token_bytes = settings.token_bytes
        self._fernet = Fernet(settings.encryption_key.get_secret_value().encode())

    def generate_token(self) -> str:
        return secrets.token_urlsafe(self._token_bytes)

    @staticmethod
    def hash_token(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    def verify_token(self, token: str, token_hash: str) -> bool:
        return hmac.compare_digest(self.hash_token(token), token_hash)

    def encrypt(self, text: str) -> str:
        return self._fernet.encrypt(text.encode()).decode()

    def decrypt(self, encrypted_text: str) -> str:
        return self._fernet.decrypt(encrypted_text.encode()).decode()

    @staticmethod
    def hash_passphrase(passphrase: str) -> str:
        salt = bcrypt.gensalt()
        hashed_passphrase = bcrypt.hashpw(passphrase.encode(), salt)
        return hashed_passphrase.decode()

    @staticmethod
    def verify_passphrase(passphrase: str, hashed_passphrase: str) -> bool:
        try:
            return bcrypt.checkpw(
                passphrase.encode(),
                hashed_passphrase.encode()
            )
        except ValueError:
            return False
