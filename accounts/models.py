
# accounts/models.py
# Custom user model for managing hotel staff, their roles, and hotel assignments.

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from django.db.models.functions import Lower
from django.db.models import UniqueConstraint
from hotels.models import Hotel

# ============================================================
# STAFF AND USER MANAGEMENT INFRASTRUCTURE
# ============================================================
class Staff(AbstractUser):
    class Role(models.TextChoices):
        SUPERADMIN = "SUPERADMIN", "System Administrator"
        ADMIN = "ADMIN", "Hotel Administrator"
        GUEST_RELATIONS = "GUEST_RELATIONS", "Guest Relations"

    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="staff_members",
        null=True,
        blank=True,
        verbose_name="Assigned Hotel",
        db_index=True
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.GUEST_RELATIONS,
        verbose_name="Role"
    )

    email = models.EmailField(
        verbose_name="Email Address",
        unique=True,
        error_messages={
            'unique': "A staff member with this email address already exists."
        }
    )

    class Meta:
        db_table = "staff"
        verbose_name = "Staff Member"
        verbose_name_plural = "Staff Members"
        constraints = [
            UniqueConstraint(Lower('username'), name='unique_lower_username'),
            UniqueConstraint(Lower('email'), name='unique_lower_email'), 
        ]

    def clean(self):
        super().clean()

        if self.role != self.Role.SUPERADMIN and not self.hotel:
            raise ValidationError(
                {"hotel": "All staff members must be assigned to a hotel, except for System Administrators."}
            )

        if self.username:
            qs = Staff.objects.filter(username__iexact=self.username)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"username": "This username is already in use. Please choose a different username."})

        if self.email:
            qs = Staff.objects.filter(email__iexact=self.email)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"email": "This email address is already in use."})

    def save(self, *args, **kwargs):
        # Automatically enables is_staff for all staff roles to ensure seamless access to the system.
        if self.role in [self.Role.SUPERADMIN, self.Role.ADMIN, self.Role.GUEST_RELATIONS]:
            self.is_staff = True
        super().save(*args, **kwargs)

    def __str__(self):
        hotel_name = self.hotel.name if self.hotel else "System"
        return f"{self.get_full_name() or self.username} - {self.role} ({hotel_name})"
