import pytest

from app.security import SecurityService


class TestSecurityService:
    def test_generate_token_returns_unique_strings(
            self,
            security_service: SecurityService
    ) -> None:
        token_1 = security_service.generate_token()
        token_2 = security_service.generate_token()

        assert isinstance(token_1, str)
        assert len(token_1) > 0
        assert token_1 != token_2

    def test_hash_token_is_deterministic_sha256(
            self,
            security_service: SecurityService
    ) -> None:
        token_1 = "test-delete-token"
        token_2 = "another-token"

        hash_1 = security_service.hash_token(token_1)
        hash_2 = security_service.hash_token(token_1)

        assert hash_1 == hash_2
        assert hash_1 != token_1
        assert len(hash_1) == 64
        assert hash_1 != security_service.hash_token(token_2)

    def test_verify_token_returns_true_for_valid_token(
            self,
            security_service: SecurityService
    ) -> None:
        token = security_service.generate_token()
        token_hash = security_service.hash_token(token)

        assert security_service.verify_token(token, token_hash) is True

    @pytest.mark.parametrize("wrong_token", ["wrong-token", ""])
    def test_verify_token_returns_false_for_wrong_token(
            self,
            security_service: SecurityService,
            wrong_token: str
    ) -> None:
        token = security_service.generate_token()
        token_hash = security_service.hash_token(token)

        assert security_service.verify_token(wrong_token, token_hash) is False

    def test_encrypt_and_decrypt_text_returns_correct_text(
            self,
            security_service: SecurityService
    ) -> None:
        secret_text = "test secret text"
        encrypted = security_service.encrypt(secret_text)

        assert encrypted != secret_text
        assert security_service.decrypt(encrypted) == secret_text
