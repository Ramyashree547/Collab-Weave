"""
Speech processing module for converting audio to text.

This module provides the SpeechProcessor class that handles:
- Converting audio files to text using Google Speech Recognition API
- Recording audio from microphone and converting to text
- Graceful error handling for speech recognition failures

Requirements: 2.2, 2.7
"""

import speech_recognition as sr
from typing import Tuple, Optional


class SpeechProcessor:
    """
    Handles speech-to-text conversion using the SpeechRecognition library.
    
    This class provides methods to process audio files and record from microphone,
    converting speech to text using Google's Speech Recognition API.
    """
    
    def __init__(self):
        """Initialize the speech recognizer."""
        self.recognizer = sr.Recognizer()
    
    def process_audio(self, audio_file: str) -> Tuple[bool, Optional[str], str]:
        """
        Convert audio file to text using speech recognition.
        
        Args:
            audio_file: Path to the audio file to process
            
        Returns:
            Tuple of (success, text, message):
                - success: True if conversion succeeded, False otherwise
                - text: Transcribed text if successful, None otherwise
                - message: Success message or error description
        """
        try:
            # Load audio file
            with sr.AudioFile(audio_file) as source:
                # Record the audio data
                audio_data = self.recognizer.record(source)
                
                # Convert speech to text using Google Speech Recognition
                text = self.recognizer.recognize_google(audio_data)
                
                if text and text.strip():
                    return True, text, "Speech successfully converted to text"
                else:
                    return False, None, "No speech detected in audio"
                    
        except sr.UnknownValueError:
            # Speech was unintelligible
            return False, None, "Could not understand the audio. Please try again with clearer speech."
            
        except sr.RequestError as e:
            # API request failed
            return False, None, f"Speech recognition service error: {str(e)}. Please check your internet connection."
            
        except FileNotFoundError:
            return False, None, f"Audio file not found: {audio_file}"
            
        except Exception as e:
            # Catch any other unexpected errors
            return False, None, f"Error processing audio: {str(e)}"
    
    def record_from_microphone(self, duration: int = 5) -> Tuple[bool, Optional[str], str]:
        """
        Record audio from microphone and convert to text.
        
        Args:
            duration: Maximum recording duration in seconds (default: 5)
            
        Returns:
            Tuple of (success, text, message):
                - success: True if recording and conversion succeeded, False otherwise
                - text: Transcribed text if successful, None otherwise
                - message: Success message or error description
        """
        try:
            # Use microphone as audio source
            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Record audio
                audio_data = self.recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
                
                # Convert speech to text using Google Speech Recognition
                text = self.recognizer.recognize_google(audio_data)
                
                if text and text.strip():
                    return True, text, "Speech successfully recorded and converted to text"
                else:
                    return False, None, "No speech detected in recording"
                    
        except sr.UnknownValueError:
            # Speech was unintelligible
            return False, None, "Could not understand the audio. Please speak more clearly."
            
        except sr.RequestError as e:
            # API request failed
            return False, None, f"Speech recognition service error: {str(e)}. Please check your internet connection."
            
        except sr.WaitTimeoutError:
            return False, None, f"No speech detected within {duration} seconds. Please try again."
            
        except OSError as e:
            # Microphone not available or permission denied
            return False, None, f"Microphone error: {str(e)}. Please check microphone permissions and availability."
            
        except Exception as e:
            # Catch any other unexpected errors
            return False, None, f"Error recording audio: {str(e)}"
