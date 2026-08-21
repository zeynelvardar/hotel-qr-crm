# accounts/models.py
# Otel personellerini, rollerini ve bağlı oldukları oteli yöneten özel kullanıcı modelidir.

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from django.db.models.functions import Lower
from django.db.models import UniqueConstraint
from hotels.models import Hotel

# ============================================================
# PERSONEL VE KULLANICI YÖNETİMİ ALTYAPISI
# ============================================================
class Staff(AbstractUser):
    class Role(models.TextChoices):
        SUPERADMIN = "SUPERADMIN", "Sistem Yöneticisi"
        ADMIN = "ADMIN", "Otel Yöneticisi"
        GUEST_RELATIONS = "GUEST_RELATIONS", "Misafir İlişkileri"

    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="staff_members",
        null=True,
        blank=True,
        verbose_name="Bağlı Olduğu otel",
        db_index=True
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.GUEST_RELATIONS,
        verbose_name="Rol"
    )

    email = models.EmailField(
        verbose_name="E-posta Adresi",
        unique=True,
        error_messages={
            'unique': "Bu e-posta adresi ile kayıtlı bir personel zaten var."
        }
    )

    class Meta:
        db_table = "staff"
        verbose_name = "Personel"
        verbose_name_plural = "Personeller"
        constraints = [
            UniqueConstraint(Lower('username'), name='unique_lower_username'),
            UniqueConstraint(Lower('email'), name='unique_lower_email'), 
        ]

    def clean(self):
        super().clean()

        if self.role != self.Role.SUPERADMIN and not self.hotel:
            raise ValidationError(
                {"hotel": "Sistem yöneticisi dışındaki personellerin bir otele bağlı olması zorunludur."}
            )

        if self.username:
            qs = Staff.objects.filter(username__iexact=self.username)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"username": "Bu kullanıcı adı zaten kullanımda. Lütfen farklı bir kullanıcı adı seçin."})

        if self.email:
            qs = Staff.objects.filter(email__iexact=self.email)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"email": "Bu e-posta adresi zaten kullanımda."})

    def save(self, *args, **kwargs):
        # Tüm personellerin sisteme sorunsuz giriş yapabilmesi için is_staff otomatik aktif edilir
        if self.role in [self.Role.SUPERADMIN, self.Role.ADMIN, self.Role.GUEST_RELATIONS]:
            self.is_staff = True
        super().save(*args, **kwargs)

    def __str__(self):
        hotel_name = self.hotel.name if self.hotel else "Sistem"
        return f"{self.get_full_name() or self.username} - {self.role} ({hotel_name})"