"""
chats/utils.py
Backward compatibility and facade layer.
"""

from chats.services.token_service import GuestTokenService
from chats.services.translation import TranslationService

# Redirect legacy function references to their corresponding service methods
generate_guest_qr_token = GuestTokenService.generate_token
translate_text = TranslationService.translate
apply_translation_fixes = TranslationService.apply_nlp_fixes

__all__ = [
    "generate_guest_qr_token",
    "translate_text",
    "apply_translation_fixes",
]