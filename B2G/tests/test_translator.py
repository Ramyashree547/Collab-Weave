"""
Unit tests for the Translator class.

Tests language detection and translation functionality with various inputs
including edge cases and error conditions.
"""

import pytest
from ai_engine.translator import Translator


class TestTranslator:
    """Test suite for the Translator class."""
    
    @pytest.fixture
    def translator(self):
        """Create a Translator instance for testing."""
        return Translator()
    
    def test_detect_language_english(self, translator):
        """Test language detection for English text."""
        text = "Hello, how are you?"
        lang = translator.detect_language(text)
        assert lang == 'en'
    
    def test_detect_language_empty_text(self, translator):
        """Test language detection with empty text defaults to English."""
        assert translator.detect_language("") == 'en'
        assert translator.detect_language("   ") == 'en'
    
    def test_translate_english_text(self, translator):
        """Test translating English text returns the same text."""
        text = "Hello, this is a test."
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert success is True
        assert translated == text
        assert source_lang == 'en'
        assert "already in English" in message
    
    def test_translate_empty_text(self, translator):
        """Test translating empty text returns error."""
        success, translated, source_lang, message = translator.translate_to_english("")
        
        assert success is False
        assert translated is None
        assert "Empty text" in message


class TestTranslatorEdgeCases:
    """Edge case tests for Translator - Requirements 2.7"""
    
    @pytest.fixture
    def translator(self):
        """Create a Translator instance for testing."""
        return Translator()
    
    def test_unsupported_language_characters(self, translator):
        """Test handling of unsupported or rare language characters."""
        text = "Test emoji"
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert isinstance(success, bool)
        assert isinstance(message, str)
        assert source_lang is not None
    
    def test_very_long_text(self, translator):
        """Test handling of very long text input."""
        text = "This is a test sentence. " * 250
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert isinstance(success, bool)
        assert isinstance(message, str)
    
    def test_text_with_only_numbers(self, translator):
        """Test handling of text containing only numbers."""
        text = "123456789"
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert isinstance(success, bool)
        assert isinstance(message, str)
    
    def test_text_with_only_special_characters(self, translator):
        """Test handling of text with only special characters."""
        text = "!@#$%^&*()"
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert isinstance(success, bool)
        assert isinstance(message, str)
    
    def test_whitespace_only_text(self, translator):
        """Test handling of whitespace-only text."""
        success, translated, source_lang, message = translator.translate_to_english("   \n\t  ")
        
        assert success is False
        assert translated is None
        assert "Empty text" in message
    
    def test_none_input(self, translator):
        """Test handling of None input."""
        try:
            success, translated, source_lang, message = translator.translate_to_english(None)
            assert success is False
        except (TypeError, AttributeError):
            pass
    
    def test_mixed_language_text(self, translator):
        """Test handling of text with mixed languages."""
        text = "Hello world test Bonjour"
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert isinstance(success, bool)
        assert isinstance(message, str)
    
    def test_text_with_urls(self, translator):
        """Test handling of text containing URLs."""
        text = "Check this out: https://example.com/page?param=value"
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert isinstance(success, bool)
        assert isinstance(message, str)
    
    def test_text_with_html_tags(self, translator):
        """Test handling of text containing HTML tags."""
        text = "<div>Hello <strong>world</strong></div>"
        success, translated, source_lang, message = translator.translate_to_english(text)
        
        assert isinstance(success, bool)
        assert isinstance(message, str)
    
    def test_detect_language_with_numbers_only(self, translator):
        """Test language detection with only numbers."""
        lang = translator.detect_language("123456")
        assert isinstance(lang, str)
        assert len(lang) >= 2
    
    def test_detect_language_with_none(self, translator):
        """Test language detection with None input."""
        try:
            lang = translator.detect_language(None)
            assert lang == 'en'
        except (TypeError, AttributeError):
            pass
