from array import array
import unittest

from backend.audio import pcm16_levels


class Pcm16LevelsTests(unittest.TestCase):
    def test_silence(self) -> None:
        self.assertEqual(pcm16_levels(bytes(20)), (0.0, 0))

    def test_known_samples(self) -> None:
        samples = array("h", [-1000, 1000, -1000, 1000])
        rms, peak = pcm16_levels(samples.tobytes())
        self.assertEqual(rms, 1000.0)
        self.assertEqual(peak, 1000)

    def test_partial_sample_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            pcm16_levels(b"\x00")


if __name__ == "__main__":
    unittest.main()
