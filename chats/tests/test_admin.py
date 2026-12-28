"""Admin registration smoke tests + utils facade tests."""

from django.test import TestCase
from django.contrib import admin

from chats.models import ChatSession, Message, Tag
from chats.utils import (
    apply_translation_fixes,
    generate_guest_qr_token,
    translate_text,
)


class AdminRegistrationTests(TestCase):
    def test_tag_registered(self):
        self.assertIn(Tag, admin.site._registry)

    def test_chat_session_registered(self):
        self.assertIn(ChatSession, admin.site._registry)

    def test_message_registered(self):
        self.assertIn(Message, admin.site._registry)
