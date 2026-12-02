from array import array
import unittest

from backend.speech import SherpaWakeWordDetector


class FakeStream:
    def __init__(self) -> None:
        self.samples = []

    def accept_waveform(self, sample_rate, samples) -> None:
        self.samples.append((sample_rate, samples))


class FakeSpotter:
    def __init__(self, result: str = "") -> None:
        self.stream = FakeStream()
        self.result = result
        self.ready = True
        self.reset_count = 0

    def create_stream(self):
        return self.stream

    def is_ready(self, stream) -> bool:
        value, self.ready = self.ready, False
        return value

    def decode_stream(self, stream) -> None:
        pass

    def get_result(self, stream) -> str:
        return self.result

    def reset_stream(self, stream) -> None:
        self.reset_count += 1


class SherpaWakeWordDetectorTests(unittest.TestCase):
    def test_pcm_is_normalized_and_detection_resets_stream(self) -> None:
        spotter = FakeSpotter("HEY_FREDDIE")
        detector = SherpaWakeWordDetector(None, None, input_gain=1.0, spotter=spotter)
        data = array("h", [-32768, 0, 16384]).tobytes()

        self.assertEqual(detector.process_pcm16(data), "HEY_FREDDIE")
        sample_rate, samples = spotter.stream.samples[0]
        self.assertEqual(sample_rate, 16_000)
        self.assertAlmostEqual(float(samples[0]), -1.0)
        self.assertAlmostEqual(float(samples[2]), 0.5)
        self.assertEqual(spotter.reset_count, 1)

    def test_partial_pcm_sample_is_rejected(self) -> None:
        detector = SherpaWakeWordDetector(None, None, spotter=FakeSpotter())
        with self.assertRaises(ValueError):
            detector.process_pcm16(b"\x00")

    def test_loud_peaks_retain_relative_amplitude(self) -> None:
        spotter = FakeSpotter()
        detector = SherpaWakeWordDetector(None, None, spotter=spotter)
        detector.process_pcm16(array("h", [8000, 16000]).tobytes())
        _, samples = spotter.stream.samples[0]
        self.assertAlmostEqual(float(samples[0]), 0.5)
        self.assertAlmostEqual(float(samples[1]), 1.0)


if __name__ == "__main__":
    unittest.main()
