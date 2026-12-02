import unittest

from backend.speech import FasterWhisperTranscriber


class Segment:
    def __init__(self, text: str) -> None:
        self.text = text


class FakeModel:
    def transcribe(self, audio, **kwargs):
        self.audio = audio
        self.kwargs = kwargs
        return iter([Segment(" turn off "), Segment(" the lights ")]), object()


class TranscriberTests(unittest.TestCase):
    def test_transcribes_pcm_in_memory_with_deterministic_settings(self) -> None:
        model = FakeModel()
        transcriber = FasterWhisperTranscriber(input_gain=1.0, model=model)
        text = transcriber.transcribe_pcm16(b"\x00\x00\xff\x7f")
        self.assertEqual(text, "turn off the lights")
        self.assertEqual(model.kwargs["language"], "en")
        self.assertFalse(model.kwargs["condition_on_previous_text"])

    def test_rejects_partial_pcm_sample(self) -> None:
        transcriber = FasterWhisperTranscriber(model=FakeModel())
        with self.assertRaises(ValueError):
            transcriber.transcribe_pcm16(b"\x00")


if __name__ == "__main__":
    unittest.main()
