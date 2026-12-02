"""Run the private Mac microphone -> local speech -> verified WiZ loop."""

from __future__ import annotations

import argparse
import asyncio
from collections import deque
from pathlib import Path
import time

import sounddevice as sd

from backend.assistant import AssistantCore
from backend.audio import SpeechSegmenter, pcm16_levels, speech_threshold
from backend.commands import CommandRouter
from backend.config import Settings
from backend.devices import SimulatedLight, VerifiedLightGroup
from backend.devices.wiz import WizLightDevice
from backend.speech import (
    FasterWhisperTranscriber,
    MacOSTextToSpeech,
    SherpaWakeWordDetector,
)
from scripts.test_microphone import find_input_device


SAMPLE_RATE = 16_000
BLOCK_SIZE = 1_600
MODEL_DIR = Path("models/sherpa-onnx-kws-zipformer-gigaspeech-3.3M-2024-01-01")


def make_assistant(settings: Settings) -> AssistantCore:
    if settings.device_backend == "wiz":
        devices = [
            WizLightDevice(
                f"bedroom-{index}",
                ip,
                signing_key=settings.wiz_udp_signing_key,
            )
            for index, ip in enumerate(settings.wiz_bulb_ips, start=1)
        ]
    else:
        devices = [SimulatedLight("bedroom-left"), SimulatedLight("bedroom-right")]
    return AssistantCore(
        CommandRouter(settings.wake_word),
        VerifiedLightGroup(devices),
    )


def capture_command(device_index: int | None, timeout: float, threshold: float) -> bytes | None:
    """Capture from the first block following the prompt."""
    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        device=device_index,
        channels=1,
        dtype="int16",
    ) as stream:
        segmenter = SpeechSegmenter(speech_rms=threshold)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            data, overflowed = stream.read(BLOCK_SIZE)
            if overflowed:
                print("Microphone overflow; continuing safely.", flush=True)
            completed = segmenter.add(bytes(data))
            if completed is not None:
                return completed
    return None


async def run(args: argparse.Namespace) -> None:
    settings = Settings.from_env()
    assistant = make_assistant(settings)
    detector = SherpaWakeWordDetector.for_phrase(MODEL_DIR, settings.wake_word)
    transcriber = FasterWhisperTranscriber()
    speaker = MacOSTextToSpeech(args.voice)
    device_index, device_name = find_input_device(args.device)

    print(f"Input: {device_name}")
    print(f'Voice assistant ready. Say "{settings.wake_word.title()}". Press Ctrl+C to stop.')
    while True:
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=1_280,
            device=device_index,
            channels=1,
            dtype="int16",
        ) as stream:
            keyword = None
            ambient = deque(maxlen=50)  # Four seconds at 80 ms per block.
            while keyword is None:
                data, overflowed = stream.read(1_280)
                if overflowed:
                    print("Microphone overflow; continuing safely.", flush=True)
                block = bytes(data)
                ambient.append(pcm16_levels(block)[0])
                keyword = detector.process_pcm16(block)

        assistant.begin_voice_command()
        print("Wake word detected. Listening...", flush=True)
        await asyncio.to_thread(speaker.speak, "Yes?")
        audio = await asyncio.to_thread(
            capture_command,
            device_index,
            settings.listen_timeout_seconds,
            speech_threshold(list(ambient)),
        )
        if audio is None:
            assistant.cancel_voice_command()
            response = "I didn't hear a command."
        else:
            transcript = await asyncio.to_thread(transcriber.transcribe_pcm16, audio)
            print(f"Heard: {transcript or '[nothing]'}", flush=True)
            response = await assistant.handle_voice_text(transcript)
        print(response, flush=True)
        await asyncio.to_thread(speaker.speak, response)
        detector.reset()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="MacBook Pro Microphone")
    parser.add_argument("--voice", default="Samantha")
    args = parser.parse_args()
    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        print("\nVoice assistant stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
