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
    name = models.CharField(max_length=50, verbose_name="Tag Name")
    color_code = models.CharField(
        max_length=7,
        default="#3B82F6",
        verbose_name="Color Code (Hex)"
    )

    class Meta:
        db_table = "tags"
        constraints = [
            models.UniqueConstraint(
                fields=["hotel", "name"],
                name="unique_hotel_tag_name"
            )
        ]
        verbose_name = "Tag"
        verbose_name_plural = "Tags"

    def __str__(self) -> str:
        return f"{self.name} ({self.hotel.name})"


class ChatSession(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ARCHIVED = "ARCHIVED", "Archived / Checked Out"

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
        verbose_name="Room Number"
    )
    guest_name = models.CharField(
        max_length=150,
        null=True,
        blank=True,
        verbose_name="Guest Name"
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
        verbose_name="Status"
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="sessions")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    check_in_date = models.DateField(null=True, blank=True, verbose_name="Check-in Date")
    check_out_date = models.DateField(null=True, blank=True, verbose_name="Check-out Date")

    if TYPE_CHECKING:
        messages: RelatedManager["Message"]

    class Meta:
        db_table = "chat_sessions"
        ordering = ["-created_at"]
        verbose_name = "Chat Session"
        verbose_name_plural = "Chat Sessions"

    def auto_archive_if_expired(self) -> bool:
        """
        Automatically archives the chat session once the guest's checkout time has passed.

        Returns:
            bool: True if the session was archived; otherwise, False.
        """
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
        """
        Validates that all tags assigned to the chat session belong to the same hotel.

        Raises:
            ValidationError: If a tag belonging to another hotel is assigned.
        """
        super().clean()
        if self.pk and self.hotel:
            invalid_tags = self.tags.exclude(hotel_id=self.hotel.pk)
            if invalid_tags.exists():
                raise ValidationError(
                    "Security Violation: Tags belonging to another hotel cannot be assigned to this chat session."
                )

    def __str__(self) -> str:
        guest = self.guest_name or "Unnamed Guest"
        room = f"Room: {self.room_number}" if self.room_number else "Room Unassigned"
        return f"{guest} ({room}, {self.hotel.name})"


class Message(models.Model):
    class SenderType(models.TextChoices):
        GUEST = "GUEST", "Guest"
        STAFF = "STAFF", "Staff"

    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name="messages",
        db_index=True
    )
    sender_type = models.CharField(
        max_length=10,
        choices=SenderType.choices,
        verbose_name="Sender Type"
    )
    sender_staff = models.ForeignKey(
        Staff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_messages"
    )
    content_original = models.TextField(verbose_name="Original Message")
    content_translated = models.TextField(
        null=True,
        blank=True,
        verbose_name="Translated Message"
    )
    detected_language = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        verbose_name="Detected Language"
    )
    is_delivered = models.BooleanField(default=False, verbose_name="Delivered")
    is_read = models.BooleanField(default=False, verbose_name="Read")
    is_deleted = models.BooleanField(default=False, verbose_name="Deleted")
    is_edited = models.BooleanField(default=False, verbose_name="Edited")
    edited_at = models.DateTimeField(null=True, blank=True, verbose_name="Last Edited At")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "messages"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["session", "created_at"]),
        ]
        verbose_name = "Message"
        verbose_name_plural = "Messages"

    def can_be_edited_or_deleted_by_staff(self) -> bool:
        """
        Determines whether a staff member can edit or delete a message.

        Staff members can edit or delete their messages within 10 minutes (600 seconds)
        of creation.

        Returns:
            bool: True if the message can be edited or deleted; otherwise, False.
        """
        if self.sender_type != self.SenderType.STAFF or self.is_deleted:
            return False

        time_elapsed = (timezone.now() - self.created_at).total_seconds()
        return 0 <= time_elapsed <= 600

    def __str__(self) -> str:
        return f"{self.sender_type} -> Session: {self.session.id} ({self.created_at})"