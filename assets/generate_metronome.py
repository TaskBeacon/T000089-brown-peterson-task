from __future__ import annotations

import math
import struct
import wave
from pathlib import Path


SAMPLE_RATE = 44_100
DURATION_S = 18.0
BEAT_HZ = 2.0
TICK_DURATION_S = 0.04
TICK_FREQUENCY_HZ = 1_000.0
AMPLITUDE = 0.32


def main() -> None:
    output = Path(__file__).resolve().parent / "audio" / "metronome_2hz_18s.wav"
    output.parent.mkdir(parents=True, exist_ok=True)
    sample_count = int(SAMPLE_RATE * DURATION_S)
    tick_samples = int(SAMPLE_RATE * TICK_DURATION_S)
    beat_samples = int(SAMPLE_RATE / BEAT_HZ)
    frames = bytearray()
    for index in range(sample_count):
        beat_offset = index % beat_samples
        value = 0.0
        if beat_offset < tick_samples:
            envelope = 1.0 - beat_offset / tick_samples
            value = AMPLITUDE * envelope * math.sin(2 * math.pi * TICK_FREQUENCY_HZ * index / SAMPLE_RATE)
        frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, value)) * 32767)))
    with wave.open(str(output), "wb") as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(SAMPLE_RATE)
        stream.writeframes(frames)


if __name__ == "__main__":
    main()
