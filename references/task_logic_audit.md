# Task Logic Audit

This audit was written directly from Brown (1958), Peterson and Peterson (1959), and Oberauer and Lewandowsky (2013) before task code was created. It does not derive the paradigm from an existing implementation.

## 1. Paradigm Intent

- Task: Brown-Peterson Task.
- Primary construct: short-term verbal retention under rehearsal-preventing distraction.
- Manipulated factors: filled retention interval (3, 6, 9, 12, 15, or 18 seconds) and backward-count decrement (3 or 4, balanced nuisance factor).
- Dependent measures: exact trigram recall, letter-position accuracy, completed-response latency, timeout rate, and recall accuracy by retention interval.
- Key citations: Peterson and Peterson (1959) provides the primary protocol; Brown (1958) provides the foundational filled-delay logic and serial-position scoring; Oberauer and Lewandowsky (2013) constrains interpretation of time effects and the need for an attention-occupying distractor.

## 2. Block/Trial Workflow

### Block Structure

- Total scored blocks: 8.
- Trials per scored block: 6, for 48 scored trials total.
- Practice: 2 trials before scored blocks.
- Randomization/counterbalancing: each scored block contains each retention interval exactly once; the six trials are shuffled. Across the session, decrement 3 and decrement 4 each occur 24 times. Trigrams and starting numbers are unique. Adjacent scored trigrams share no letters, including across block boundaries.
- Condition weight policy:
  - `task.condition_weights` is omitted because a paper-constrained custom schedule is used.
  - `TaskSettings.resolve_condition_weights()` is therefore not used.
- Condition generation method:
  - Custom `generate_session_schedule(...)`, followed by a pass-through block generator.
  - Simple labels cannot jointly guarantee interval-once-per-six balancing, a 24/24 decrement split, unique three-digit numbers, unique low-association consonant trigrams, and no letter overlap between successive trials.
  - Each generated condition is a `TrialSpec` containing `condition_id`, `retention_s`, `decrement`, `trigram`, `start_number`, and `item_id`.
- Runtime-generated trial values:
  - No core experimental factor is chosen inside `run_trial.py`.
  - The full plan is generated before the first scored block from `task.plan_seed`; practice uses a distinct deterministic seed.

### Trial State Machine

1. State name: `encoding`
   - Onset trigger: condition-specific retention/decrement encoding trigger.
   - Stimuli shown: large Latin consonant trigram, three-digit start number, and compact decrement instruction.
   - Valid keys: none.
   - Timeout behavior: advances after 1.5 seconds.
   - Next state: `distractor`.
2. State name: `distractor`
   - Onset trigger: condition-specific retention-interval trigger.
   - Stimuli shown: neutral central dot; 2-Hz metronome audio. The participant counts backward aloud from the encoded number using the encoded decrement.
   - Valid keys: none.
   - Timeout behavior: advances after the scheduled 3/6/9/12/15/18 seconds.
   - Next state: `recall_position_1`.
3. State name: `recall_position_1`
   - Onset trigger: recall cue.
   - Stimuli shown: red signal circle, serial position 1/3, and empty response display.
   - Valid keys: English consonants except Y.
   - Timeout behavior: ends recall and marks all missing positions.
   - Next state: `recall_position_2` after a key.
4. State name: `recall_position_2`
   - Onset trigger: letter-entry continuation.
   - Stimuli shown: red signal circle, serial position 2/3, and the first typed letter.
   - Valid keys: English consonants except Y.
   - Timeout behavior: ends recall and marks remaining positions.
   - Next state: `recall_position_3` after a key.
5. State name: `recall_position_3`
   - Onset trigger: letter-entry continuation.
   - Stimuli shown: red signal circle, serial position 3/3, and the first two typed letters.
   - Valid keys: English consonants except Y.
   - Timeout behavior: ends recall.
   - Next state: practice feedback when applicable, otherwise `iti`.
6. State name: `practice_feedback` (practice only)
   - Onset trigger: correct or incorrect feedback trigger.
   - Stimuli shown: target trigram, entered response, and correctness.
   - Valid keys: none.
   - Timeout behavior: advances after 1.0 second.
   - Next state: `iti`.
7. State name: `iti`
   - Onset trigger: ITI trigger.
   - Stimuli shown: central plus.
   - Valid keys: none.
   - Timeout behavior: advances after 0.75 seconds.
   - Next state: next trial or block break.

## 3. Condition Semantics

For each combination of `retention_{3|6|9|12|15|18}s_step_{3|4}`:

- Condition ID: the retention duration and decrement are explicit in the scheduled condition identifier.
- Participant-facing meaning: all conditions look identical except for the displayed starting number/decrement and the objectively different duration of the counting period. Internal condition tokens are never displayed.
- Concrete stimulus realization: a three-letter consonant string and three-digit number appear during encoding, followed by a neutral visual counting screen plus metronome ticks, then a red serial-recall cue.
- Outcome rules: whole-trigram correct only if all three letters match in order; per-position accuracy is also recorded. A timeout produces missing letters and an incorrect trial.

Participant-facing text source:

- Static instructions, prompts, labels, and feedback are defined in `config/*.yaml` stimuli.
- Runtime item values are inserted using `stim_bank.get_and_format(...)`.
- Chinese localization swaps YAML text and SimHei without code changes; Latin consonant stimuli and keyboard keys remain protocol materials.

## 4. Response and Scoring Rules

- Response mapping: one consonant key for each of the three serial positions.
- Response key source: `task.recall_keys` in config.
- Missing-response policy: after the shared 15-second recall deadline expires, unanswered positions are empty and the trial is incorrect.
- Correctness logic: Brown's positional rule is used; each consonant is correct only in its original serial position. Exact recall requires 3/3 positions correct.
- Reward/penalty updates: none.
- Running metrics: exact-recall accuracy, mean letter-position accuracy, timeout count, and accuracy by retention interval.

## 5. Stimulus Layout Plan

- Screen name: `encoding`.
- Stimulus IDs shown together: `encoding_trigram`, `encoding_number`, `encoding_step`.
- Layout anchors: trigram at `[0, 2.2]`, start number at `[0, -0.2]`, decrement at `[0, -2.2]`.
- Size/spacing: trigram height 1.5 deg; number 1.2 deg; instruction 0.55 deg with wrap width 18 deg.
- Readability/overlap checks: vertical separation is at least 1.45 deg after text extents; QA screenshots must confirm no overlap at 1280x800.
- Rationale: creates a clear memory-item hierarchy while retaining the immediate item-to-number sequence.
- Screen name: `recall`.
- Stimulus IDs shown together: `recall_cue`, `recall_prompt`, `recall_typed`.
- Layout anchors: red circle at `[0, 3.0]`, position prompt at `[0, 0.8]`, typed response at `[0, -1.3]`.
- Size/spacing: cue diameter 1.2 deg; prompt 0.65 deg; typed response 1.2 deg.
- Readability/overlap checks: elements occupy separate vertical bands; typed letters cannot overlap the prompt.
- Rationale: visibly reconstructs the red recall signal while supporting serial keyboard entry.

## 6. Trigger Plan

- Experiment/block lifecycle: `experiment_start=1`, `block_start=10`, `block_end=19`, `experiment_end=99`.
- Encoding onset by retention interval: 20-25; decrement is recorded in task factors.
- Distractor onset by retention interval: 30-35.
- Recall cue: 40; letter response: 41; recall timeout: 42.
- Practice feedback correct/incorrect: 50/51.
- ITI: 60.

## 7. Architecture Decisions (Auditability)

- `main.py` runtime flow style: one explicit mode-aware flow with practice, eight scored blocks, breaks, and summary.
- `utils.py` used: yes.
- Exact purpose: immutable `TrialSpec`, deterministic cross-trial session scheduling, pass-through block slicing, and summary calculation.
- Custom controller used: no.
- Why PsyFlow-native path is insufficient: no controller is needed; the only custom extension is a literature-required cross-trial condition generator.
- Legacy/backward-compatibility fallback logic required: no.

## 8. Inference Log

- Decision: use deterministic generated consonant trigrams rather than the historical 48-item Witmer list.
  - Why inference was required: the paper specifies the association ceiling but does not print the item list.
  - Citation-supported rationale: Peterson requires low-association consonant syllables and no adjacent letter overlap; Brown excludes Y and forbids within-trial repetition.
- Decision: present trigram/number visually for 1.5 seconds.
  - Why inference was required: the primary study used spoken presentation paced at 2 Hz, whereas this baseline is a computerized visual task.
  - Citation-supported rationale: Figure 1 fixes the item order and pacing; Brown demonstrates valid visual presentation of consonant material.
- Decision: use three sequential key captures under one shared deadline.
  - Why inference was required: the original response was spoken and timed until all three letters were complete.
  - Citation-supported rationale: Peterson records response completion latency and Brown scores serial position.
- Decision: use 0.75-second fixation after completed recall.
  - Why inference was required: early response completion leaves unused time inside the historical 15-second signal-to-next-trial interval.
  - Citation-supported rationale: the paper establishes a 15-second recall envelope but not a computerized postresponse display.

## Contract Note

- Participant-facing labels/instructions/options are config-defined.
- `src/run_trial.py` will only orchestrate phases and format scheduled item values.

### Reproducibility update

The two practice rows and 48 scored rows retain separate identities. Partial recall contributes position credit. The shared 15 s recall budget includes all three responses. Latency sums the recorded responses only and remains missing when no letter was entered. The metronome is a single 18 s asset stopped at the end of each distractor.
