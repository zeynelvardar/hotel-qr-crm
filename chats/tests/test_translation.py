"""TranslationService unit tests — glossary hits, guards, NLP fixes, HTTP layer."""

import json
import urllib.error
from unittest.mock import MagicMock, patch

from django.test import SimpleTestCase

from chats.services.translation import TranslationService


class IsAlreadyInTargetLanguageTests(SimpleTestCase):
    def test_empty_text(self):
        self.assertFalse(TranslationService.is_already_in_target_language("", "en"))

    def test_russian_text_detected_for_ru_target(self):
        self.assertTrue(
            TranslationService.is_already_in_target_language("Здравствуйте", "ru")
        )

    def test_latin_text_detected_for_en_target(self):
        self.assertTrue(
            TranslationService.is_already_in_target_language("Hello there", "en")
        )

    def test_turkish_chars_block_en_detection(self):
        self.assertFalse(
            TranslationService.is_already_in_target_language("Günaydın", "en")
        )

    def test_turkish_target_with_turkish_chars(self):
        self.assertTrue(
            TranslationService.is_already_in_target_language("Günaydın", "tr")
        )

    def test_unknown_target_returns_false(self):
        self.assertFalse(
            TranslationService.is_already_in_target_language("Hello", "xx")
        )


class ApplyNlpFixesTests(SimpleTestCase):
    def test_non_cyrillic_text_unchanged(self):
        text = "Hello world"
        self.assertEqual(TranslationService.apply_nlp_fixes(text), text)

    def test_cyrillic_nomert_replaced(self):
        result = TranslationService.apply_nlp_fixes("Уберите номер 101")
        self.assertIn("комнату", result)
        self.assertNotIn("номер", result)

    def test_cyrillic_bronirovat_replaced(self):
        result = TranslationService.apply_nlp_fixes("забронировать стол")
        self.assertIn("сделать бронирование", result)


class TranslateTests(SimpleTestCase):
    def test_empty_text_returns_none(self):
        result, lang = TranslationService.translate("", "tr")
        self.assertIsNone(result)
        self.assertIsNone(lang)

    def test_same_source_and_target_explicit(self):
        result, lang = TranslationService.translate("hello", "en", source_lang="en")
        self.assertIsNone(result)
        self.assertEqual(lang, "en")

    def test_already_target_language_returns_none(self):
        # "hello" is plain Latin -> already English -> skip translation to en
        result, lang = TranslationService.translate("hello", "en", source_lang="auto")
        self.assertIsNone(result)
        self.assertEqual(lang, "en")

    @patch("chats.services.translation.urllib.request.urlopen")
    def test_exact_match_glossary_to_tr(self, mock_urlopen):
        result, lang = TranslationService.translate("hello", "tr", source_lang="auto")

        mock_urlopen.assert_not_called()  # must come from the glossary
        self.assertIsNotNone(result)
        self.assertEqual(lang, "auto")


class TranslateHttpLayerTests(SimpleTestCase):
    """HTTP path mocked — verify result, error handling, detected-language guard."""

    def _mock_response(self, payload):
        resp = MagicMock()
        resp.status = 200
        resp.read.return_value = json.dumps(payload).encode("utf-8")
        resp.__enter__ = lambda s: s
        resp.__exit__ = MagicMock(return_value=False)
        return resp

    @patch("chats.services.translation.urllib.request.urlopen")
    def test_http_success_returns_translation(self, mock_urlopen):
        mock_urlopen.return_value = self._mock_response(
            {"translatedText": "Merhaba dünya", "detectedLanguage": {"language": "en"}}
        )

        result, lang = TranslationService.translate(
            "xyzzy plugh foobar", "tr", source_lang="auto"
        )

        mock_urlopen.assert_called_once()
        self.assertEqual(result, "Merhaba dünya")
        self.assertEqual(lang, "en")

    @patch("chats.services.translation.urllib.request.urlopen")
    def test_http_detected_same_as_target_returns_none(self, mock_urlopen):
        mock_urlopen.return_value = self._mock_response(
            {"translatedText": "Hallo", "detectedLanguage": {"language": "tr"}}
        )

        result, lang = TranslationService.translate(
            "some random text qqq", "tr", source_lang="auto"
        )

        mock_urlopen.assert_called_once()
        self.assertIsNone(result)
        self.assertEqual(lang, "tr")

    @patch("chats.services.translation.urllib.request.urlopen")
    def test_http_error_returns_none(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.URLError("connection refused")

        result, lang = TranslationService.translate(
            "random text qqq www", "tr", source_lang="auto"
        )

        mock_urlopen.assert_called_once()
        self.assertIsNone(result)
        self.assertIsNone(lang)

    @patch("chats.services.translation.urllib.request.urlopen")
    def test_identical_translation_returns_none(self, mock_urlopen):
        # API echoes the same text in upper case
        mock_urlopen.return_value = self._mock_response(
            {"translatedText": "SAME TEXT", "detectedLanguage": {"language": "en"}}
        )

        result, lang = TranslationService.translate(
            "same text", "tr", source_lang="auto"
        )

        mock_urlopen.assert_called_once()
        self.assertIsNone(result)
        self.assertEqual(lang, "en")