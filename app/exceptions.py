class AppError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class SecretNotFoundError(AppError):
    def __init__(self, secret_id: str):
        super().__init__(f"Secret with id '{secret_id}' not found or expired")


class InvalidDeleteTokenError(AppError):
    def __init__(self, message: str = "Invalid delete token"):
        super().__init__(message)


class InvalidPassphraseError(AppError):
    def __init__(self, message: str = "Invalid passphrase"):
        super().__init__(message)
