
from django.test import TestCase
from django.contrib import admin

from chats.models import ChatSession, Message, Tag
from chats.utils import (
    apply_translation_fixes,
    generate_guest_qr_token,
    translate_text,
)

class UtilsFacadeTests(TestCase):
    def test_generate_guest_qr_token_is_callable(self):
        token = generate_guest_qr_token(hotel_id=1, room_number="101")
        self.assertIsInstance(token, str)
        self.assertTrue(len(token) > 10)

    def test_translate_text_is_callable(self):
        # Returns tuple (translated, detected_lang) or (None, None) on failure
        result = translate_text("hello", target_lang="tr", source_lang="auto")
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)

    def test_apply_translation_fixes_passthrough(self):
        # Non-Cyrillic text should be unchanged
        text = "Hello world"
        self.assertEqual(apply_translation_fixes(text), text)
