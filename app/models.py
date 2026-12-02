from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Secret:
    id: str
    encrypted_text: str
    expires_at: datetime
