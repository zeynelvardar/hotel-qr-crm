"""Test factories for the hotels app."""

import itertools

from .models import CannedResponse, Hotel


class HotelFactory:
    _counter = itertools.count(1)

    @classmethod
    def create(cls, name=None, is_active=True, welcome_message=None, **kwargs):
        n = next(cls._counter)
        return Hotel.objects.create(
            name=name or f"Hotel {n}",
            is_active=is_active,
            welcome_message=welcome_message or f"Welcome {n}",
            **kwargs,
        )


class CannedResponseFactory:
    _counter = itertools.count(1)

    @classmethod
    def create(cls, hotel, title=None, content=None, **kwargs):
        n = next(cls._counter)
        return CannedResponse.objects.create(
            hotel=hotel,
            title=title or f"Template {n}",
            content=content or f"Content {n}",
            **kwargs,
        )