"""
chats/serializers.py
"""

from datetime import date
from typing import Any, Optional
from django.utils import timezone
from rest_framework import serializers

from .models import ChatSession, Message, Tag

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = [
            "id",
            "session",
            "sender_type",
            "sender_staff",
            "content_original",
            "content_translated",
            "detected_language",
            "is_delivered",
            "is_read",
            "is_deleted",
            "is_edited",
            "edited_at",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "is_delivered",
            "is_read",
            "is_deleted",
            "is_edited",
            "edited_at",
            "created_at",
        ]

    def validate_content_original(self, value: Optional[str]) -> str:
        if not value or not value.strip():
            raise serializers.ValidationError("Mesaj alanı boş bırakılamaz.")
        cleaned = value.strip()
        if len(cleaned) > 2000:
            raise serializers.ValidationError("Mesaj uzunluğu maksimum 2000 karakter olabilir.")
        return cleaned


class MessageUpdateSerializer(serializers.Serializer):
    """Hem 'content_original' hem de 'content' anahtlarlarını kabul edip doğrulayan güncelleme serializer'ı."""
    content_original = serializers.CharField(required=False, allow_blank=True, trim_whitespace=False)
    content = serializers.CharField(required=False, allow_blank=True, trim_whitespace=False)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        raw_content = attrs.get("content_original") or attrs.get("content")
        if not raw_content or not isinstance(raw_content, str) or not raw_content.strip():
            raise serializers.ValidationError({"error": "Geçerli bir mesaj içeriği girilmelidir."})

        cleaned = raw_content.strip()
        if len(cleaned) > 2000:
            raise serializers.ValidationError({"error": "Mesaj 2000 karakterden uzun olamaz."})
        attrs["cleaned_content"] = cleaned
        return attrs


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name", "color_code"]
        read_only_fields = ["id"]


class ChatSessionSerializer(serializers.ModelSerializer):
    last_message = serializers.SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = [
            "id",
            "hotel_id",
            "guest_name",
            "room_number",
            "check_in_date",
            "check_out_date",
            "status",
            "tags",
            "unread_count",
            "created_at",
            "updated_at",
            "last_message",
        ]
        read_only_fields = ["id", "hotel_id", "created_at", "updated_at"]


    def get_unread_count(self, obj: ChatSession) -> int:
        if hasattr(obj, "unread_count"):
            return getattr(obj, "unread_count")
        return obj.messages.filter(
            sender_type=Message.SenderType.GUEST,
            is_read=False,
            is_deleted=False,
        ).count()

    def get_last_message(self, obj: ChatSession) -> Optional[dict[str, Any]]:
        prefetched = getattr(obj, "prefetched_last_message_list", None)
        if prefetched:
            last_msg = prefetched[0] if len(prefetched) > 0 else None
        else:
            last_msg = obj.messages.order_by("-created_at").first()

        if last_msg:
            return dict(MessageSerializer(last_msg).data)
        return None


class SessionUpdateSerializer(serializers.ModelSerializer):
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False,
    )

    class Meta:
        model = ChatSession
        fields = [
            "guest_name",
            "room_number",
            "check_in_date",
            "check_out_date",
            "tags",
            "status",
        ]

    def validate_tags(self, value: list[Tag]) -> list[Tag]:
        """Tenant izolasyonu: Başka otelin tag'lerinin eklenmesini engeller"""
        session_instance = getattr(self, "instance", None) # ChatSession objesi
        if session_instance and getattr(session_instance, "hotel", None):
            session_hotel_id = session_instance.hotel.pk
            for tag in value:
                tag_hotel_id = tag.hotel.pk if getattr(tag, "hotel", None) else None
                if tag_hotel_id != session_hotel_id:
                    raise serializers.ValidationError(
                        f"'{tag.name}' etiketi bu otele ait değil."
                    )
        return value

    def validate_room_number(self, value: Optional[str]) -> Optional[str]:
        return value.strip().upper() if value else value

    def validate_guest_name(self, value: Optional[str]) -> Optional[str]:
        return value.strip() if value else value

    def validate_check_out_date(self, value: Optional[date]) -> Optional[date]:
        if value and value < timezone.now().date():
            raise serializers.ValidationError("Çıkış tarihi bugünden önce bir tarih olamaz.")
        return value

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        check_in = attrs.get("check_in_date") or getattr(self.instance, "check_in_date", None)
        check_out = attrs.get("check_out_date") or getattr(self.instance, "check_out_date", None)

        if check_in and check_out and check_out < check_in:
            raise serializers.ValidationError({
                "check_out_date": "Çıkış tarihi, giriş tarihinden önce olamaz."
            })
        return attrs


class GuestProfileUpdateSerializer(serializers.Serializer):
    guest_name = serializers.CharField(
        max_length=120, required=False, allow_blank=True, allow_null=True
    )
    room_number = serializers.CharField(
        max_length=20, required=False, allow_blank=True, allow_null=True
    )
    room_pending = serializers.BooleanField(required=False, default=False)

    def validate_guest_name(self, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        room_pending = attrs.get("room_pending", False)
        raw_room = attrs.get("room_number")

        if room_pending or raw_room is None:
            attrs["cleaned_room_number"] = None
        else:
            cleaned = raw_room.strip().upper()
            attrs["cleaned_room_number"] = cleaned or None
        return attrs