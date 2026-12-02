"""Local wake-word and speech-recognition adapters."""

from .wake_word import SherpaWakeWordDetector
from .transcriber import FasterWhisperTranscriber
from .tts import MacOSTextToSpeech

__all__ = [
    "FasterWhisperTranscriber",
    "MacOSTextToSpeech",
    "SherpaWakeWordDetector",
]
