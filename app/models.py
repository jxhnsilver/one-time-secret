from datetime import datetime

from pydantic import BaseModel


class Secret(BaseModel):
    id: str
    encrypted_text: str
    passphrase_hash: str | None = None
    delete_token_hash: str
    expires_at: datetime
