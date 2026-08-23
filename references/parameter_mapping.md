# Parameter Mapping

## Mapping Table

| Parameter ID | Config Path | Implemented Value | Source Paper ID | Evidence (quote/figure/table) | Decision Type | Notes |
|---|---|---|---|---|---|---|
| `retention_intervals` | `task.retention_intervals_s` | `[3, 6, 9, 12, 15, 18]` seconds | `W2088974767` | Experiment I Method: each participant was tested at 3, 6, 9, 12, 15, and 18 seconds. | `direct` | The full classic interval manipulation is retained. |
| `scored_trial_count` | `task.total_trials` | `48` | `W2088974767` | Experiment I Materials and Procedure: 48 consonant syllables; eight tests at each of six intervals. | `direct` | Implemented as eight scored blocks of six trials. |
| `block_balance` | `task.trial_per_block` | `6` | `W2088974767` | A specific recall interval occurred once in each successive block of six presentations. | `direct` | Each scored block contains every interval exactly once. |
| `decrement_steps` | `task.decrement_steps` | `[3, 4]` | `W2088974767` | Participants counted backward by three on half the trials and by four on the remainder. | `direct` | Session schedule balances both steps 24/24. |
| `metronome_rate` | `task.metronome_hz` | `2.0 Hz` | `W2088974767` | Experiment I Procedure: experimenter and participant spoke in rhythm with a metronome clicking twice per second. | `direct` | A generated 2-Hz tick track paces overt counting. |
| `recall_deadline` | `timing.recall_window` | `15.0 s` | `W2088974767` | Responses during the 15-second interval after the recall signal were recorded. | `direct` | A shared 15-second deadline covers all three serial-position key responses. |
| `practice_trials` | `task.practice_trials` | `2` | `W2088974767` | Experiment I Procedure: two practice trials were given with correction for procedural deviations. | `direct` | Computerized practice provides correctness feedback. |
| `memory_material` | `task.consonants`, schedule generator | 48 unique three-consonant strings; vowels and Y excluded; no repeated letter within a string | `W2088974767`; `W1998654733` | Peterson used 48 low-association consonant syllables; Brown excluded Y and repeated no consonant within a trial. | `adapted` | The exact historical Witmer list was unavailable; deterministic low-pronounceability strings preserve material class and constraints. |
| `successive_overlap` | session schedule generator | Adjacent scored strings share no letters | `W2088974767` | Experiment I Procedure: no two successive items contained letters in common. | `direct` | Enforced across block boundaries by one precompiled session plan. |
| `starting_numbers` | session schedule generator | Unique three-digit values from 300-999 | `W2088974767` | Materials: 48 three-digit numbers obtained from a random-number table. | `adapted` | Seeded computer sampling replaces the paper table while preserving the stimulus class. |
| `encoding_duration` | `timing.encoding_duration` | `1.5 s` | `W2088974767` | Figure 1 shows three letters and three digits spoken at two items per second before the recall interval. | `adapted` | A single visual display lasts the equivalent six metronome half-beats. |
| `presentation_modality` | `stimuli.encoding_display` | Visual Latin trigram plus three-digit number and decrement | `W1998654733`; `W2088974767` | Brown visually presented consonant pairs; Peterson orally presented the trigram and number. | `adapted` | Computerized baseline uses a visual display while retaining exact material and order. |
| `iti_duration` | `timing.iti_duration` | `0.75 s` after recall | `W2088974767` | The next presentation began 15 seconds after the recall signal; this interval included the response period. | `inferred` | The 15-second recall deadline preserves the cited intertrial envelope; a short fixation separates completed responses. |
| `condition_generation` | `src.utils.generate_session_schedule` | Precompiled deterministic schedule | `W2088974767` | Interval-once-per-six, half step-3/half step-4, unique syllables, and zero adjacent letter overlap are simultaneous session constraints. | `direct` | Custom scheduling is required because label-only generation cannot enforce cross-trial material constraints. |

Decision type values:

- `direct`
- `adapted`
- `inferred`
