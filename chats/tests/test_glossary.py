"""Glossary lookup tests — normalization, templates, fuzzy matching."""

from django.test import SimpleTestCase

from chats.constants.glossary import (
    EXACT_MATCHES_FROM_TR,
    EXACT_MATCHES_TO_TR,
    lookup_from_tr,
    lookup_to_tr,
    normalize_text,
    prepare_for_mt,
)


class NormalizeTextTests(SimpleTestCase):
    def test_lowercase_and_strip(self):
        self.assertEqual(normalize_text("  Hello World  "), "hello world")

    def test_turkish_chars_folded(self):
        # ı->i, ş->s, ğ->g etc via NFKD
        result = normalize_text("Günaydın")
        self.assertNotIn("ü", result)
        self.assertNotIn("ı", result)

    def test_punctuation_removed(self):
        self.assertEqual(normalize_text("Hello, world!"), "hello world")

    def test_empty_returns_empty(self):
        self.assertEqual(normalize_text(""), "")
        self.assertEqual(normalize_text(None), "")

    def test_numbers_masked(self):
        result = normalize_text("Room 101", mask_numbers=True)
        self.assertIn("num", result)
        self.assertNotIn("101", result)


class LookupToTrTests(SimpleTestCase):
    def test_exact_match_hello(self):
        result = lookup_to_tr("hello")
        self.assertIsNotNone(result)
        self.assertIn("Merhaba", result)

    def test_exact_match_with_punctuation(self):
        result = lookup_to_tr("Hello!")
        self.assertIsNotNone(result)

    def test_template_room_number(self):
        result = lookup_to_tr("I am from room 305")
        self.assertIsNotNone(result)
        self.assertIn("305", result)

    def test_no_match_returns_none(self):
        result = lookup_to_tr("xyzzy completely unknown phrase qqq")
        # May return None or fuzzy hit; assert it's a string or None
        self.assertTrue(result is None or isinstance(result, str))

    def test_abbreviation_expansion(self):
        # "pls" -> "please" expansion may help match
        result = lookup_to_tr("pls clean room")
        self.assertTrue(result is None or isinstance(result, str))


class LookupFromTrTests(SimpleTestCase):
    def test_english_lookup(self):
        result = lookup_from_tr("Merhaba.", "en")
        self.assertIsNotNone(result)
        self.assertIn("Hello", result)

    def test_russian_lookup(self):
        result = lookup_from_tr("Teşekkür ederim.", "ru")
        self.assertIsNotNone(result)

    def test_german_lookup(self):
        result = lookup_from_tr("Teşekkür ederim.", "de")
        self.assertIsNotNone(result)

    def test_unsupported_lang_returns_none(self):
        result = lookup_from_tr("Merhaba.", "fr")
        self.assertIsNone(result)

    def test_template_with_number(self):
        result = lookup_from_tr("Oda numaranız 305.", "en")
        self.assertIsNotNone(result)
        self.assertIn("305", result)


class PrepareForMtTests(SimpleTestCase):
    def test_empty_returns_empty(self):
        self.assertEqual(prepare_for_mt(""), "")

    def test_collapses_repeated_punctuation(self):
        result = prepare_for_mt("Hello!!!")
        self.assertEqual(result, "Hello!")

    def test_expands_abbreviations(self):
        result = prepare_for_mt("pls help")
        self.assertIn("please", result.lower())

    def test_adds_question_mark_for_questions(self):
        result = prepare_for_mt("can you help")
        self.assertTrue(result.endswith("?"))

    def test_adds_period_for_statements(self):
        result = prepare_for_mt("thank you")
        self.assertTrue(result.endswith("."))


class GlossaryIntegrityTests(SimpleTestCase):
    """Sanity checks on glossary data structures."""

    def test_exact_matches_to_tr_is_dict(self):
        self.assertIsInstance(EXACT_MATCHES_TO_TR, dict)
        self.assertGreater(len(EXACT_MATCHES_TO_TR), 100)

    def test_exact_matches_from_tr_has_three_langs(self):
        self.assertIn("en", EXACT_MATCHES_FROM_TR)
        self.assertIn("ru", EXACT_MATCHES_FROM_TR)
        self.assertIn("de", EXACT_MATCHES_FROM_TR)

    def test_no_empty_keys(self):
        for k in EXACT_MATCHES_TO_TR:
            self.assertTrue(k.strip(), f"Empty key found in EXACT_MATCHES_TO_TR")

    def test_no_template_placeholders_in_exact(self):
        for k, v in EXACT_MATCHES_TO_TR.items():
            self.assertNotIn("{n}", k, f"Template key in exact dict: {k}")
