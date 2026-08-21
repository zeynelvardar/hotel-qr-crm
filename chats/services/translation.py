"""
chats/services/translation.py
LibreTranslate entegrasyonu, NLP Regex önişleme, Script Guard ve Glossary Cache servisi.
"""
import json
import logging
import re
import urllib.error
import urllib.request
from typing import Any, Optional, Tuple

from django.conf import settings
from chats.constants.glossary import EXACT_MATCHES_FROM_TR, EXACT_MATCHES_TO_TR

logger = logging.getLogger(__name__)

RAW_BASE_URL = getattr(settings, "LIBRETRANSLATE_URL", "http://libretranslate:5000").rstrip("/")
LIBRETRANSLATE_URL = f"{RAW_BASE_URL}/translate" if not RAW_BASE_URL.endswith("/translate") else RAW_BASE_URL
REQUEST_TIMEOUT = float(getattr(settings, "TRANSLATION_TIMEOUT", 3.0))

TURKISH_CHAR_PATTERN = re.compile(r'[çğıöşüÇĞİÖŞÜ]')
CYRILLIC_PATTERN = re.compile(r'[\u0400-\u04FF]')


class TranslationService:
    @staticmethod
    def _normalize_text(text: str) -> str:
        """Exact match aramaları için noktalama ve fazla boşlukları temizler."""
        cleaned = text.lower().strip()
        cleaned = re.sub(r'[\r\n\t]+', ' ', cleaned)
        return " ".join(cleaned.split())

    @classmethod
    def is_already_in_target_language(cls, text: str, target_lang: str) -> bool:
        """
        O(1) Sezgisel Kontrol: Metin zaten hedef dilde yazılmışsa 
        LibreTranslate HTTP isteğini atlayarak sistemi rahatlatır.
        """
        if not text:
            return False
        
        target = target_lang.lower().strip()
        
        # 1. Rusça hedefi kontrolü: Kiril harfleri içeriyorsa zaten Rusçadır.
        if target == "ru" and bool(CYRILLIC_PATTERN.search(text)):
            return True

        # 2. İngilizce hedefi kontrolü: Türkçe veya Kiril karakter içermeyen Latin metinler.
        if target == "en":
            if not bool(TURKISH_CHAR_PATTERN.search(text)) and not bool(CYRILLIC_PATTERN.search(text)):
                # Kiril veya Türkçe spesifik karakter yoksa ve temel ASCII Latin ise İngilizce kabul edilir
                return True

        # 3. Türkçe hedefi kontrolü
        if target == "tr":
            if bool(TURKISH_CHAR_PATTERN.search(text)):
                return True

        return False

    @staticmethod
    def apply_nlp_fixes(text: str) -> str:
        """Kiril alfabeli metinlerde sektörel terim düzeltmelerini uygular."""
        if bool(CYRILLIC_PATTERN.search(text)):
            text = re.sub(r'(?iu)(?<!\w)убрать\s+номер(?!\w)', 'убрать комнату', text)
            text = re.sub(r'(?iu)(?<!\w)уберите\s+номер(?!\w)', 'уберите комнату', text)
            text = re.sub(r'(?iu)(?<!\w)уборка\s+номера(?!\w)', 'уборка комнаты', text)
            text = re.sub(r'(?iu)(?<!\w)гостевые\s+отношения(?!\w)', 'отдел по связям с гостями', text)
            text = re.sub(r'(?iu)(?<!\w)переселить(?!\w)', 'переселить в другую комнату', text)
            text = re.sub(r'(?iu)(?<!\w)забронировать(?!\w)', 'сделать бронирование', text)
            
            text = re.sub(r'(?iu)(?<!\w)номере(?!\w)', 'комнате', text)
            text = re.sub(r'(?iu)(?<!\w)номера(?!\w)', 'комнаты', text)
            text = re.sub(r'(?iu)(?<!\w)номер(?!\w)', 'комната', text)
        return text

    @staticmethod
    def _extract_detected_language(result_data: dict) -> Optional[str]:
        raw_detect: Any = result_data.get("detectedLanguage")
        if isinstance(raw_detect, dict):
            return raw_detect.get("language", "").lower() or None
        if isinstance(raw_detect, str):
            return raw_detect.lower() or None
        return None

    @classmethod
    def translate(
        cls,
        text: str,
        target_lang: str = "tr",
        source_lang: str = "auto"
    ) -> Tuple[Optional[str], Optional[str]]:
        if not text or not text.strip():
            return None, None

        cleaned_text = text.strip()
        normalized_text = cls._normalize_text(cleaned_text)
        target_lang = target_lang.lower().strip()
        source_lang = source_lang.lower().strip()

        # Kaynak ve hedef dil açıkça eşitse çeviri yapma
        if source_lang != "auto" and source_lang == target_lang:
            return None, source_lang

        # KATMAN 0: O(1) Dil Özdeşlik Koruması (EN->EN ve RU->RU engeli)
        if source_lang == "auto" and cls.is_already_in_target_language(cleaned_text, target_lang):
            return None, target_lang

        # KATMAN 1: Exact Match Kontrolü
        if target_lang == "tr":
            if normalized_text in EXACT_MATCHES_TO_TR:
                return EXACT_MATCHES_TO_TR[normalized_text], "auto"
        else:
            target_dict = EXACT_MATCHES_FROM_TR.get(target_lang, {})
            if normalized_text in target_dict:
                return target_dict[normalized_text], "tr"

        # KATMAN 2: NLP Pre-Processing
        optimized_text = cls.apply_nlp_fixes(cleaned_text)

        # KATMAN 3: HTTP API Çağrısı
        payload = json.dumps({
            "q": optimized_text,
            "source": source_lang,
            "target": target_lang,
            "format": "text"
        }).encode("utf-8")

        req = urllib.request.Request(
            LIBRETRANSLATE_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as response:
                if response.status == 200:
                    response_data = json.loads(response.read().decode("utf-8"))
                    translated_text = response_data.get("translatedText", "").strip()
                    detected_lang = cls._extract_detected_language(response_data)

                    # Kaynak dil hedef dille aynı tespit edilmişse çeviri üretme
                    if detected_lang and detected_lang == target_lang:
                        return None, detected_lang

                    # Çeviri orijinal metinle birebir aynıysa çeviri üretme
                    if translated_text.lower() == cleaned_text.lower():
                        return None, detected_lang

                    return (translated_text if translated_text else None), detected_lang

        except urllib.error.HTTPError as http_err:
            error_body = http_err.read().decode("utf-8", errors="ignore")
            logger.error(
                f"[TranslationService] HTTP {http_err.code} Error calling {LIBRETRANSLATE_URL}: {error_body}"
            )
            return None, None
        except urllib.error.URLError as url_err:
            logger.error(
                f"[TranslationService] Network connection error to {LIBRETRANSLATE_URL}: {url_err.reason}"
            )
            return None, None
        except Exception as e:
            logger.error(f"[TranslationService] Unexpected failure: {str(e)}", exc_info=True)
            return None, None

        return None, None