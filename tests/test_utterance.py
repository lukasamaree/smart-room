import unittest

from backend.audio import SpeechSegmenter, speech_threshold


def pcm_block(value: int, samples: int = 1600) -> bytes:
    return value.to_bytes(2, "little", signed=True) * samples


class SpeechSegmenterTests(unittest.TestCase):
    def test_collects_speech_with_pre_roll_and_trailing_silence(self) -> None:
        segmenter = SpeechSegmenter(
            speech_rms=100,
            blocks_per_second=10,
            pre_roll_seconds=0.2,
            trailing_silence_seconds=0.2,
        )
        self.assertIsNone(segmenter.add(pcm_block(0)))
        self.assertIsNone(segmenter.add(pcm_block(0)))
        self.assertIsNone(segmenter.add(pcm_block(500)))
        self.assertIsNone(segmenter.add(pcm_block(0)))
        completed = segmenter.add(pcm_block(0))
        self.assertEqual(len(completed or b""), 4 * 1600 * 2)

    def test_never_starts_for_silence(self) -> None:
        segmenter = SpeechSegmenter(speech_rms=100)
        for _ in range(20):
            self.assertIsNone(segmenter.add(pcm_block(5)))

    def test_threshold_tracks_ambient_with_a_floor(self) -> None:
        self.assertEqual(speech_threshold([1, 2, 3]), 40)
        self.assertEqual(speech_threshold([80] * 20 + [4000]), 120)

    def test_command_over_background_with_loud_beats(self) -> None:
        threshold = speech_threshold([100, 110, 4000, 120] * 8)
        segmenter = SpeechSegmenter(speech_rms=threshold)
        self.assertIsNone(segmenter.add(pcm_block(230)))
        for _ in range(7):
            self.assertIsNone(segmenter.add(pcm_block(110)))
        self.assertIsNotNone(segmenter.add(pcm_block(110)))


if __name__ == "__main__":
    unittest.main()
