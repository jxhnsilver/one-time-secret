from datetime import datetime

from pydantic import BaseModel


class Secret(BaseModel):
    id: str
    encrypted_text: str
    expires_at: datetime
