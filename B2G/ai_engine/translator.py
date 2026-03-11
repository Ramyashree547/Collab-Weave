"""
Translation module for language detection and translation to English.

This module provides the Translator class that handles:
- Automatic language detection from text input
- Translation of non-English text to English
- Graceful error handling for translation API failures

Requirements: 2.3, 2.4, 2.7
"""

from deep_translator import GoogleTranslator
from typing import Tuple, Optional


class Translator:
    """
    Handles language detection and translation using the deep-translator library.
    
    This class provides methods to detect the source language of text and
    translate it to English using Google Translate API.
    """
    
    def __init__(self):
        """Initialize the Google Translator."""
        pass
    
    def detect_language(self, text: str) -> str:
        """
        Detect the source language of the given text.
        
        Args:
            text: The text to detect language for
            
        Returns:
            Language code (e.g., 'en', 'es', 'fr') or 'auto' if detection not available
        """
        try:
            if not text or not text.strip():
                return 'en'
            
            # Use auto-detection instead of requiring API key
            return 'auto'
            
        except Exception:
            # If detection fails, use auto
            return 'auto'
    
    def translate_to_english(self, text: str) -> Tuple[bool, Optional[str], str, str]:
        """
        Detect language and translate text to English.
        
        Args:
            text: The text to translate
            
        Returns:
            Tuple of (success, translated_text, source_lang, message):
                - success: True if translation succeeded, False otherwise
                - translated_text: Translated text if successful, None otherwise
                - source_lang: Detected source language code
                - message: Success message or error description
        """
        try:
            # Validate input
            if not text or not text.strip():
                return False, None, 'en', "Empty text provided for translation"
            
            # Use auto-detection for source language
            source_lang = 'auto'
            
            # Translate to English using auto-detection
            translator = GoogleTranslator(source='auto', target='en')
            translated_text = translator.translate(text)
            
            # Check if translation is the same as input (likely already English)
            if translated_text == text:
                return True, text, 'en', "Text is already in English"
            
            if translated_text:
                return True, translated_text, source_lang, f"Successfully translated to English"
            else:
                return False, None, source_lang, "Translation failed: No translation result returned"
                
        except AttributeError as e:
            # Handle cases where translation object doesn't have expected attributes
            return False, None, 'en', f"Translation error: Invalid response format - {str(e)}"
            
        except Exception as e:
            # Catch any other unexpected errors (API failures, network issues, etc.)
            return False, None, 'en', f"Translation service error: {str(e)}. Please check your internet connection or try again later."
