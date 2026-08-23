# Brown-Peterson Task Flow Brief

## Canonical source

- Task: `T000089-brown-peterson-task`
- Stable implementation: `src/run_trial.py`, `src/utils.py`, and `config/config.yaml`
- Figure purpose: show the six retention-delay conditions and the invariant three-stage trial sequence.

## Required flow

Each scored trial follows the same left-to-right sequence:

1. **Encode — 1.5 s:** one consonant trigram, one three-digit starting number, and the instruction to subtract 3 or 4 appear together.
2. **Count backward — 3/6/9/12/15/18 s:** the memory display disappears; a neutral dot remains while a 2-Hz auditory metronome paces spoken backward counting.
3. **Recall — 15 s maximum:** a red circle signals stop; the participant enters the three consonants in original serial order.

Practice alone adds 1.0-s corrective feedback. Every scored trial ends with a 0.75-s fixation ITI. These practice-only/terminal details should appear as a compact footer rather than extra screens in every row.

## Condition matrix

Use six horizontal rows labeled `3 s`, `6 s`, `9 s`, `12 s`, `15 s`, and `18 s`. In every row, keep the encoding and recall mockups equal in size. Only the width of the central counting arrow/timeline should increase with retention duration. Mark `−3 or −4` as a balanced task factor, not as a separate condition row.

## Screen mockups

- Encoding screen: off-white task background; large `CHJ`; blue `506`; small `Subtract 3` below.
- Counting screen: central neutral gray dot, small metronome/tick icon, and a short example sequence such as `506, 503, 500…`.
- Recall screen: red circle above a serial response prompt, with three letter slots such as `C  H  J`.

## Visual constraints

- Landscape scientific infographic, approximately 16:9.
- Reserve the top 16–18% as blank off-white space for the fixed TaskBeacon watermark/title header.
- No generated title, logo, legend, branding, decorative illustration, people, or photorealism.
- Use crisp vector-like UI mockups, dark gray labels, one restrained blue accent, and red only for the recall cue.
- All six rows must be aligned, non-overlapping, readable at README scale, and use the exact timings above.

## Audit targets

- Six and only six retention rows.
- No confusion between the 1.5-s encoding duration and the variable retention interval.
- Counting display contains no visible memory trigram.
- Recall cue is red and response shows exactly three consonant positions.
- Increasing retention durations are represented by proportionally increasing timelines, without stretching the task screens themselves.

