"""
Unit tests for the SpeechProcessor class.

Tests cover:
- Error handling for missing files
- Error handling for speech recognition failures
- Basic functionality validation
"""

import pytest
from ai_engine.speech_processor import SpeechProcessor


class TestSpeechProcessor:
    """Test suite for SpeechProcessor class."""
    
    def test_initialization(self):
        """Test that SpeechProcessor initializes correctly."""
        processor = SpeechProcessor()
        assert processor.recognizer is not None
    
    def test_process_audio_file_not_found(self):
        """Test error handling when audio file doesn't exist."""
        processor = SpeechProcessor()
        success, text, message = processor.process_audio("nonexistent_file.wav")
        
        assert success is False
        assert text is None
        assert "not found" in message.lower()
    
    def test_process_audio_invalid_file(self):
        """Test error handling when audio file is invalid."""
        processor = SpeechProcessor()
        # Try to process a non-audio file
        success, text, message = processor.process_audio("requirements.txt")
        
        assert success is False
        assert text is None
        assert "error" in message.lower()
    
    def test_record_from_microphone_returns_tuple(self):
        """Test that record_from_microphone returns the expected tuple format."""
        processor = SpeechProcessor()
        # This will likely fail due to no microphone in test environment,
        # but we can verify it returns the correct tuple structure
        result = processor.record_from_microphone(duration=1)
        
        assert isinstance(result, tuple)
        assert len(result) == 3
        success, text, message = result
        assert isinstance(success, bool)
        assert text is None or isinstance(text, str)
        assert isinstance(message, str)


class TestSpeechProcessorEdgeCases:
    """Edge case tests for SpeechProcessor - Requirements 2.7"""
    
    def test_empty_audio_file(self):
        """Test handling of empty audio file."""
        processor = SpeechProcessor()
        # Test with a non-existent empty file
        success, text, message = processor.process_audio("")
        
        assert success is False
        assert text is None
        assert isinstance(message, str)
        assert len(message) > 0
    
    def test_corrupted_audio_file(self):
        """Test handling of corrupted/invalid audio data."""
        processor = SpeechProcessor()
        # Try to process a text file as audio (simulates corrupted data)
        success, text, message = processor.process_audio("README.md")
        
        assert success is False
        assert text is None
        assert "error" in message.lower()
    
    def test_unsupported_audio_format(self):
        """Test handling of unsupported audio format."""
        processor = SpeechProcessor()
        # Try to process a file with wrong extension
        success, text, message = processor.process_audio("test.xyz")
        
        assert success is False
        assert text is None
        assert isinstance(message, str)
    
    def test_process_audio_with_special_characters_in_path(self):
        """Test handling of file paths with special characters."""
        processor = SpeechProcessor()
        success, text, message = processor.process_audio("audio/file with spaces & special!.wav")
        
        assert success is False
        assert text is None
        assert isinstance(message, str)
    
    def test_record_from_microphone_zero_duration(self):
        """Test recording with zero duration."""
        processor = SpeechProcessor()
        result = processor.record_from_microphone(duration=0)
        
        assert isinstance(result, tuple)
        assert len(result) == 3
        success, text, message = result
        assert isinstance(success, bool)
        assert isinstance(message, str)
    
    def test_record_from_microphone_negative_duration(self):
        """Test recording with negative duration."""
        processor = SpeechProcessor()
        result = processor.record_from_microphone(duration=-1)
        
        assert isinstance(result, tuple)
        assert len(result) == 3
        success, text, message = result
        assert isinstance(success, bool)
        assert isinstance(message, str)
