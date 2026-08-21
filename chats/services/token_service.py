# chats/services/guest_token.py
from typing import Any, Dict, Union
from django.core import signing


class GuestTokenService:
    @staticmethod
    def generate_token(hotel_id: Union[int, str], room_number: str) -> str:
        payload = {
            'hotel_id': str(hotel_id),
            'room': str(room_number).strip()
        }
        return signing.dumps(payload)

    @staticmethod
    def decode_token(token: str, max_age: int | None = None) -> Dict[str, Any]:
        return signing.loads(token, max_age=max_age)