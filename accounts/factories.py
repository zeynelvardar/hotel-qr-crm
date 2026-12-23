"""Test factories for the accounts app (Staff model)."""

import itertools

from django.contrib.auth.hashers import make_password

from hotels.models import Hotel
from .models import Staff


class HotelFactory:
    """Lightweight Hotel factory (plain class, no external deps)."""

    _counter = itertools.count(1)

    @classmethod
    def create(cls, name=None, is_active=True, welcome_message=None, **kwargs):
        n = next(cls._counter)
        return Hotel.objects.create(
            name=name or f"Test Hotel {n}",
            is_active=is_active,
            welcome_message=welcome_message or f"Welcome to Test Hotel {n}",
            **kwargs,
        )


class StaffFactory:
    """Factory for Staff users with sane defaults per role."""

    _counter = itertools.count(1)

    @classmethod
    def _unique(cls, prefix):
        return f"{prefix}{next(cls._counter)}"

    @classmethod
    def create(cls, hotel=None, role=Staff.Role.GUEST_RELATIONS, password="testpass123", **kwargs):
        n = next(cls._counter)
        username = kwargs.pop("username", f"staff{n}")
        email = kwargs.pop("email", f"staff{n}@example.com")
        user = Staff(
            username=username,
            email=email,
            first_name=kwargs.pop("first_name", "Test"),
            last_name=kwargs.pop("last_name", f"Staff{n}"),
            hotel=hotel,
            role=role,
            is_active=kwargs.pop("is_active", True),
            **kwargs,
        )
        user.set_password(password)
        user.save()
        return user

    @classmethod
    def admin(cls, hotel=None, **kwargs):
        return cls.create(hotel=hotel, role=Staff.Role.ADMIN, **kwargs)

    @classmethod
    def guest_relations(cls, hotel=None, **kwargs):
        return cls.create(hotel=hotel, role=Staff.Role.GUEST_RELATIONS, **kwargs)

    @classmethod
    def superadmin(cls, **kwargs):
        """Platform-level superuser: no hotel, is_superuser=True."""
        user = cls.create(hotel=None, role=Staff.Role.SUPERADMIN, **kwargs)
        user.is_superuser = True
        user.is_staff = True
        user.save(update_fields=["is_superuser", "is_staff"])
        return user