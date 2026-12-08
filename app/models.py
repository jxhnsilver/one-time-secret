from datetime import datetime

from pydantic import BaseModel


class Secret(BaseModel):
    id: str
    encrypted_text: str
    delete_token_hash: str
    expires_at: datetime
