"""
chats/models.py
"""

from datetime import datetime, time
from typing import TYPE_CHECKING
import uuid

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from accounts.models import Staff
from hotels.models import Hotel

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager


class Tag(models.Model):
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="tags",
        db_index=True
    )
    name = models.CharField(max_length=50, verbose_name="Etiket Adı")
    color_code = models.CharField(
        max_length=7,
        default="#3B82F6",
        verbose_name="Renk Kodu (Hex)"
    )

    class Meta:
        db_table = "tags"
        constraints = [
            models.UniqueConstraint(
                fields=["hotel", "name"],
                name="unique_hotel_tag_name"
            )
        ]
        verbose_name = "Etiket"
        verbose_name_plural = "Etiketler"

    def __str__(self) -> str:
        return f"{self.name} ({self.hotel.name})"


class ChatSession(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Aktif"
        ARCHIVED = "ARCHIVED", "Arşivlendi / Check-Out"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="chat_sessions",
        db_index=True
    )
    room_number = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="Oda Numarası"
    )
    guest_name = models.CharField(
        max_length=150,
        null=True,
        blank=True,
        verbose_name="Misafir Adı"
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
        verbose_name="Durum"
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="sessions")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    check_in_date = models.DateField(null=True, blank=True, verbose_name="Giriş Tarihi")
    check_out_date = models.DateField(null=True, blank=True, verbose_name="Çıkış Tarihi")

    if TYPE_CHECKING:
        messages: RelatedManager["Message"]

    class Meta:
        db_table = "chat_sessions"
        ordering = ["-created_at"]
        verbose_name = "Sohbet Oturumu"
        verbose_name_plural = "Sohbet Oturumları"

    def auto_archive_if_expired(self) -> bool:
        if not self.check_out_date or self.status == self.Status.ARCHIVED:
            return False

        checkout_datetime = timezone.make_aware(
            datetime.combine(self.check_out_date, time(12, 0, 0)),
            timezone.get_current_timezone()
        )

        if timezone.now() >= checkout_datetime:
            self.status = self.Status.ARCHIVED
            self.save(update_fields=["status", "updated_at"])
            return True

        return False

    def clean(self) -> None:
        super().clean()
        if self.pk and self.hotel:
            invalid_tags = self.tags.exclude(hotel_id=self.hotel.pk)
            if invalid_tags.exists():
                raise ValidationError(
                    "Güvenlik İhlali: Bu sohbet oturumuna başka bir otele ait etiketler eklenemez!"
                )

    def __str__(self) -> str:
        guest = self.guest_name or "İsimsiz"
        room = f"Oda: {self.room_number}" if self.room_number else "Oda Belirsiz"
        return f"{guest} ({room}, {self.hotel.name})"


class Message(models.Model):
    class SenderType(models.TextChoices):
        GUEST = "GUEST", "Misafir"
        STAFF = "STAFF", "Personel"

    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name="messages",
        db_index=True
    )
    sender_type = models.CharField(
        max_length=10,
        choices=SenderType.choices,
        verbose_name="Gönderen Tipi"
    )
    sender_staff = models.ForeignKey(
        Staff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_messages"
    )
    content_original = models.TextField(verbose_name="Orijinal Mesaj")
    content_translated = models.TextField(
        null=True,
        blank=True,
        verbose_name="Çevrilmiş Mesaj"
    )
    detected_language = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        verbose_name="Algılanan Dil"
    )
    is_delivered = models.BooleanField(default=False, verbose_name="İletildi mi?")
    is_read = models.BooleanField(default=False, verbose_name="Görüldü / Okundu mu?")
    is_deleted = models.BooleanField(default=False, verbose_name="Silindi mi?")
    is_edited = models.BooleanField(default=False, verbose_name="Düzenlendi mi?")
    edited_at = models.DateTimeField(null=True, blank=True, verbose_name="Düzenleme Tarihi")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "messages"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["session", "created_at"]),
        ]
        verbose_name = "Mesaj"
        verbose_name_plural = "Mesajlar"

    def can_be_edited_or_deleted_by_staff(self) -> bool:
        """Personel mesajları 10 dakika (600 sn) içerisinde düzenleyebilir/silebilir."""
        if self.sender_type != self.SenderType.STAFF or self.is_deleted:
            return False

        time_elapsed = (timezone.now() - self.created_at).total_seconds()
        return 0 <= time_elapsed <= 600

    def __str__(self) -> str:
        return f"{self.sender_type} -> Session: {self.session.id} ({self.created_at})"