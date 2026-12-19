"""
chats/consumers.py
"""

import json
import logging
from typing import Any, Optional
from urllib.parse import parse_qs
import uuid

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.core import signing
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.signing import BadSignature
from django.utils import timezone

from accounts.models import Staff
from hotels.models import Hotel
from .models import ChatSession, Message
from .utils import translate_text

logger = logging.getLogger(__name__)


class GuestChatConsumer(AsyncWebsocketConsumer):
    guest_group_name: str
    hotel_staff_group: Optional[str]
    guest_uuid: str
    session_obj: Optional[ChatSession]

    async def connect(self) -> None:
        url_route = self.scope.get("url_route", {})
        kwargs = url_route.get("kwargs", {})
        raw_uuid = kwargs.get("session_uuid") or kwargs.get("uuid")

        try:
            self.guest_uuid = str(uuid.UUID(str(raw_uuid)))
        except (ValueError, TypeError):
            await self.close(code=4000)
            return

        query_string = self.scope.get("query_string", b"").decode("utf-8")
        parsed_params = parse_qs(query_string)
        token = parsed_params.get("token", [None])[0]

        hotel_id = None
        room_number = None

        if token:
            try:
                untrusted_data = signing.loads(token)
                hotel_id = untrusted_data.get("hotel_id")
                room_number = untrusted_data.get("room")
            except BadSignature:
                logger.warning(f"🚨 [GUEST WS] Geçersiz imza veya manipüle edilmiş token: {self.guest_uuid}")
                await self.close(code=4003)
                return

        session_tuple = await self.get_or_create_session(self.guest_uuid, hotel_id, room_number)
        self.session_obj, is_new_session = session_tuple

        if not self.session_obj:
            logger.warning(f"❌ [GUEST WS] Oturum bulunamadı/oluşturulamadı: {self.guest_uuid}")
            await self.close(code=4000)
            return

        self._setup_group_names()
        await self.channel_layer.group_add(self.guest_group_name, self.channel_name)
        await self.accept()

        if self.hotel_staff_group:
            await self.channel_layer.group_send(self.hotel_staff_group, {
                "type": "user_status_change",
                "session_uuid": self.guest_uuid,
                "is_online": True
            })

        read_msg_ids = await self.mark_staff_messages_as_read(self.guest_uuid)
        if read_msg_ids and self.hotel_staff_group:
            await self.channel_layer.group_send(self.hotel_staff_group, {
                "type": "messages_read",
                "session_uuid": self.guest_uuid,
                "message_ids": read_msg_ids
            })

        if is_new_session:
            await self.trigger_welcome_message(self.session_obj)

    async def disconnect(self, close_code: int) -> None:
        if hasattr(self, "guest_group_name"):
            await self.channel_layer.group_discard(self.guest_group_name, self.channel_name)

        staff_group = getattr(self, "hotel_staff_group", None)
        if staff_group and hasattr(self, "guest_uuid"):
            await self.channel_layer.group_send(staff_group, {
                "type": "user_status_change",
                "session_uuid": self.guest_uuid,
                "is_online": False
            })

    def check_rate_limit(self) -> bool:
        if not hasattr(self, "guest_uuid"):
            return False

        cache_key = f"ws_ratelimit_guest_{self.guest_uuid}"
        added = cache.add(cache_key, 1, timeout=3)
        if not added:
            try:
                count = cache.incr(cache_key)
                if count > 6:
                    return True
            except ValueError:
                cache.set(cache_key, 1, timeout=3)
        return False

    async def receive(self, text_data: str | None = None, bytes_data: bytes | None = None) -> None:
        if not text_data:
            return

        try:
            parsed_data = json.loads(text_data)
        except (json.JSONDecodeError, TypeError):
            return

        if not isinstance(parsed_data, dict):
            return

        msg_type = parsed_data.get("type")

        if msg_type == "presence_change":
            is_online = bool(parsed_data.get("is_online", True))
            if self.hotel_staff_group:
                await self.channel_layer.group_send(self.hotel_staff_group, {
                    "type": "user_status_change",
                    "session_uuid": self.guest_uuid,
                    "is_online": is_online
                })
            return

        if msg_type == "read_receipt":
            read_msg_ids = await self.mark_staff_messages_as_read(self.guest_uuid)
            if read_msg_ids and self.hotel_staff_group:
                await self.channel_layer.group_send(self.hotel_staff_group, {
                    "type": "messages_read",
                    "session_uuid": self.guest_uuid,
                    "message_ids": read_msg_ids
                })
            return

        message_content = parsed_data.get("content") or parsed_data.get("message")
        client_temp_id = parsed_data.get("temp_id")

        if not message_content or not isinstance(message_content, str):
            return

        cleaned_text = message_content.strip()
        if not cleaned_text or len(cleaned_text) > 2000 or not self.session_obj:
            return

        if self.check_rate_limit():
            logger.warning(f"⚠️ [GUEST WS] Rate limit aşıldı: {self.guest_uuid}")
            if client_temp_id:
                await self.send(text_data=json.dumps({
                    "type": "message_failed",
                    "temp_id": client_temp_id
                }))
            return

        # Misafir mesajını Türkçeye çevir
        translate_res = await database_sync_to_async(translate_text)(
            cleaned_text, target_lang="tr", source_lang="auto"
        )
        
        if isinstance(translate_res, tuple) and len(translate_res) == 2:
            translated_text, detected_lang = translate_res
        else:
            translated_text, detected_lang = None, "auto"

        saved_message = await self.save_message(
            self.session_obj,
            cleaned_text,
            translated_text=translated_text,
            detected_lang=detected_lang
        )
        if not saved_message:
            return

        payload = {
            "type": "chat_message",
            "message_id": str(saved_message.pk),
            "temp_id": client_temp_id,
            "session_uuid": self.guest_uuid,
            "content": saved_message.content_original,
            "content_translated": saved_message.content_translated,
            "detected_language": saved_message.detected_language,
            "sender_type": "GUEST",
            "is_delivered": True,
            "is_read": False,
            "created_at": saved_message.created_at.isoformat()
        }

        await self.channel_layer.group_send(self.guest_group_name, payload)
        if self.hotel_staff_group:
            await self.channel_layer.group_send(self.hotel_staff_group, payload)

    async def chat_message(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def message_edited(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def message_deleted(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def session_meta_updated(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def mark_staff_messages_as_read(self, session_uuid: str) -> list[str]:
        unread_qs = Message.objects.filter(
            session_id=session_uuid,
            sender_type="STAFF",
            is_read=False
        )
        msg_ids = list(unread_qs.values_list("id", flat=True))
        if msg_ids:
            unread_qs.update(is_delivered=True, is_read=True)
        return [str(m_id) for m_id in msg_ids]

    @database_sync_to_async
    def get_or_create_session(
        self,
        uuid_str: str,
        hotel_id: Optional[int] = None,
        room_number: Optional[str] = None
    ) -> tuple[Optional[ChatSession], bool]:
        try:
            session = ChatSession.objects.select_related("hotel").get(id=uuid_str)
            return session, False
        except ChatSession.DoesNotExist:
            target_hotel = None
            if hotel_id:
                target_hotel = Hotel.objects.filter(id=hotel_id).first()
            
            if not target_hotel:
                target_hotel = Hotel.objects.first()

            if not target_hotel:
                logger.error("🚨 Sistemde kayıtlı hiçbir Otel (Hotel) bulunmuyor!")
                return None, False

            try:
                session = ChatSession.objects.create(
                    id=uuid_str,
                    hotel=target_hotel,
                    room_number=room_number,
                    status=ChatSession.Status.ACTIVE
                )
                return session, True
            except (ValidationError, ValueError) as e:
                logger.error(f"❌ [Session Create Error] {e}")
                return None, False
        except (ValidationError, ValueError):
            return None, False

    @database_sync_to_async
    def create_system_message(self, session: ChatSession, content: str, translated: Optional[str] = None, lang: Optional[str] = None) -> Optional[Message]:
        return Message.objects.create(
            session=session,
            sender_type=Message.SenderType.STAFF,
            content_original=content,
            content_translated=translated,
            detected_language=lang,
            is_delivered=True,
            is_read=False
        )

    @database_sync_to_async
    def save_message(
        self,
        session: ChatSession,
        content: str,
        translated_text: Optional[str] = None,
        detected_lang: Optional[str] = None
    ) -> Optional[Message]:
        session.updated_at = timezone.now()
        session.save(update_fields=["updated_at"])

        return Message.objects.create(
            session=session,
            sender_type=Message.SenderType.GUEST,
            content_original=content,
            content_translated=translated_text,
            detected_language=detected_lang,
            is_delivered=True,
            is_read=False
        )

    @database_sync_to_async
    def get_hotel_welcome_message(self, session: ChatSession) -> str:
        default_msg = "Değerli Misafirimiz, Hoş Geldiniz. Size nasıl yardımcı olabilirim?"
        hotel = getattr(session, "hotel", None)
        return getattr(hotel, "welcome_message", default_msg) if hotel else default_msg

    async def trigger_welcome_message(self, session: ChatSession) -> None:
        welcome_text = await self.get_hotel_welcome_message(session)
        
        translate_res = await database_sync_to_async(translate_text)(
            welcome_text, target_lang="en", source_lang="tr"
        )
        translated_welcome = translate_res[0] if isinstance(translate_res, tuple) else None

        saved_msg = await self.create_system_message(
            session, 
            welcome_text, 
            translated=translated_welcome, 
            lang="en"
        )
        if not saved_msg:
            return

        payload = {
            "type": "chat_message",
            "message_id": str(saved_msg.pk),
            "session_uuid": self.guest_uuid,
            "content": saved_msg.content_original,
            "content_translated": saved_msg.content_translated,
            "detected_language": saved_msg.detected_language,
            "sender_type": "STAFF",
            "is_delivered": True,
            "is_read": False,
            "created_at": saved_msg.created_at.isoformat()
        }

        await self.channel_layer.group_send(self.guest_group_name, payload)
        if self.hotel_staff_group:
            await self.channel_layer.group_send(self.hotel_staff_group, payload)

    def _setup_group_names(self) -> None:
        self.guest_group_name = f"session_{self.guest_uuid}"
        self.hotel_staff_group = None
        if self.session_obj:
            hotel_id = getattr(self.session_obj, "hotel_id", None)
            if hotel_id:
                self.hotel_staff_group = f"hotel_{hotel_id}_staff"


class StaffChatConsumer(AsyncWebsocketConsumer):
    staff_group_name: str
    hotel_id: int
    staff_id: int
    staff_username: str

    @database_sync_to_async
    def get_user_info(self) -> Optional[dict[str, Any]]:
        user = self.scope.get("user")
        if not user or not user.is_authenticated:
            return None

        hotel = getattr(user, "hotel", None)
        hotel_id = hotel.pk if hotel else getattr(user, "hotel_id", None)

        if not hotel_id and getattr(user, "is_superuser", False):
            first_hotel = Hotel.objects.first()
            if first_hotel:
                hotel_id = first_hotel.pk

        if not hotel_id:
            return None

        return {
            "staff_id": user.id,
            "hotel_id": hotel_id,
            "username": getattr(user, "username", "Personel")
        }

    @database_sync_to_async
    def get_last_guest_language(self, session_uuid: str) -> str:
        last_guest_msg = Message.objects.filter(
            session_id=session_uuid,
            sender_type=Message.SenderType.GUEST,
            detected_language__isnull=False
        ).order_by("-created_at").first()

        if last_guest_msg and last_guest_msg.detected_language:
            return last_guest_msg.detected_language
        return "en"

    async def connect(self) -> None:
        user_info = await self.get_user_info()
        if not user_info:
            await self.close(code=4001)
            return

        self.hotel_id = user_info["hotel_id"]
        self.staff_id = user_info["staff_id"]
        self.staff_username = user_info["username"]
        self.staff_group_name = f"hotel_{self.hotel_id}_staff"

        await self.channel_layer.group_add(self.staff_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code: int) -> None:
        if hasattr(self, "staff_group_name"):
            await self.channel_layer.group_discard(self.staff_group_name, self.channel_name)

    async def receive(self, text_data: str | None = None, bytes_data: bytes | None = None) -> None:
        if not text_data:
            return

        try:
            data = json.loads(text_data)
        except (json.JSONDecodeError, TypeError):
            return

        session_uuid = data.get("session_uuid")
        content = data.get("content") or data.get("message")

        if not session_uuid or not content or not isinstance(content, str):
            return

        cleaned_content = content.strip()
        if not cleaned_content or len(cleaned_content) > 2000:
            return

        target_guest_lang = await self.get_last_guest_language(session_uuid)
        translated_text = None

        # Personel mesajını hedef misafir diline çevir (Hedef dil Türkçe değilse)
        if target_guest_lang and target_guest_lang != "tr":
            translate_res = await database_sync_to_async(translate_text)(
                cleaned_content, target_lang=target_guest_lang, source_lang="auto"
            )
            if isinstance(translate_res, tuple) and len(translate_res) == 2:
                raw_translated = translate_res[0]
            else:
                raw_translated = None

            if raw_translated and raw_translated.strip().lower() != cleaned_content.lower():
                translated_text = raw_translated

        saved_message = await self.save_staff_message(
            session_uuid,
            cleaned_content,
            self.staff_id,
            self.hotel_id,
            translated_text=translated_text,
            target_lang=target_guest_lang if translated_text else None
        )
        if not saved_message:
            return

        payload = {
            "type": "chat_message",
            "message_id": str(saved_message.pk),
            "id": str(saved_message.pk),
            "session_uuid": str(session_uuid),
            "content": saved_message.content_original,
            "content_translated": saved_message.content_translated,
            "detected_language": saved_message.detected_language,
            "sender_type": "STAFF",
            "is_delivered": True,
            "is_read": False,
            "created_at": saved_message.created_at.isoformat()
        }

        guest_group = f"session_{session_uuid}"
        await self.channel_layer.group_send(guest_group, payload)
        await self.channel_layer.group_send(self.staff_group_name, payload)

    async def chat_message(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def message_edited(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def message_deleted(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def messages_read(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def user_status_change(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    async def session_meta_updated(self, event: dict[str, Any]) -> None:
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def save_staff_message(
        self,
        uuid_str: str,
        content: str,
        staff_id: int,
        hotel_id: int,
        translated_text: Optional[str] = None,
        target_lang: Optional[str] = None
    ) -> Optional[Message]:
        try:
            session = ChatSession.objects.get(id=uuid_str, hotel_id=hotel_id)
            staff = Staff.objects.filter(id=staff_id).first()

            session.updated_at = timezone.now()
            session.save(update_fields=["updated_at"])

            return Message.objects.create(
                session=session,
                sender_type=Message.SenderType.STAFF,
                sender_staff=staff,
                content_original=content,
                content_translated=translated_text,
                detected_language=target_lang,
                is_delivered=True,
                is_read=False
            )
        except (ChatSession.DoesNotExist, ValidationError, ValueError):
            return None