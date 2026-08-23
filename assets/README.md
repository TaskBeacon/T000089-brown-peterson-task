# Assets

`audio/metronome_2hz_18s.wav` is a deterministic, reference-aligned pacing track for the backward-counting interval. It contains a 40-ms, 1000-Hz tick every 500 ms (2 Hz) for 18 seconds, matching Peterson and Peterson's metronome rate.

Regenerate it from the task root with:

```powershell
python assets/generate_metronome.py
```

The WAV file is mono, 16-bit PCM at 44.1 kHz. It is generated specifically for this task and has no external licensing dependency.
