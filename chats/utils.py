"""
chats/utils.py
Geriye dönük uyumluluk ve facade katmanı.
"""
from chats.services.token_service import GuestTokenService
from chats.services.translation import TranslationService

# Eski fonksiyon referanslarını yönlendir
generate_guest_qr_token = GuestTokenService.generate_token
translate_text = TranslationService.translate
apply_translation_fixes = TranslationService.apply_nlp_fixes

__all__ = [
    "generate_guest_qr_token",
    "translate_text",
    "apply_translation_fixes",
]