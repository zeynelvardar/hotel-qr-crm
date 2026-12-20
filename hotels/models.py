# Hotel Model

import uuid
from django.db import models  # The models module allows database tables to be defined as Python classes.

# ============================================================
# HOTEL MANAGEMENT INFRASTRUCTURE
# ============================================================
class Hotel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)  # Assigns a unique identifier to each record.
    name = models.CharField(max_length=255, verbose_name="Hotel Name")  # Allows the user to enter the hotel name.
    is_active = models.BooleanField(default=True, verbose_name="Is Active?")  # Indicates whether the hotel is active.
    welcome_message = models.TextField(
        default="Merhaba! Size nasıl yardımcı olabiliriz?",
        verbose_name="Welcome Message"
    )
    created_at = models.DateTimeField(auto_now_add=True)  # Automatically records the current date and time when the record is first created.
    updated_at = models.DateTimeField(auto_now=True)  # Automatically updates the date and time whenever the record is modified.

    class Meta:  # Defines Django model options.
        db_table = "hotels"
        verbose_name = "Hotel"
        verbose_name_plural = "Hotels"

    def __str__(self):  # Defines the human-readable representation of the object.
        return self.name


# ============================================================
# CANNED RESPONSE MANAGEMENT
# ============================================================
class CannedResponse(models.Model):  # Database model representing predefined responses.
    hotel = models.ForeignKey(  # Establishes a many-to-one relationship with the Hotel model.
        Hotel,  # Specifies which hotel this record belongs to.
        on_delete=models.CASCADE,  # Deletes associated canned responses when the hotel is deleted.
        related_name="canned_responses",
        db_index=True,  # Creates a database index to improve query performance.
        verbose_name="Related Hotel"
    )

    title = models.CharField(max_length=100, verbose_name="Shortcut Title")
    content = models.TextField(verbose_name="Canned Response Content")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Creation Date")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Last Updated")

    class Meta:
        db_table = "canned_responses"
        verbose_name = "Canned Response"
        verbose_name_plural = "Canned Responses"

        constraints = [
            models.UniqueConstraint(
                fields=["hotel", "title"],
                name="unique_hotel_canned_response_title"
            )
        ]


    def __str__(self):
        return f"{self.title} ({self.hotel.name})"