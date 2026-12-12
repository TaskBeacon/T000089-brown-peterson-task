# CHANGELOG

## Unreleased · 2026-12-13

- The two practice rows and 48 scored rows retain separate identities. Partial recall contributes position credit. The shared 15 s recall budget includes all three responses. Latency sums the recorded responses only and remains missing when no letter was entered. The metronome is a single 18 s asset stopped at the end of each distractor.

All notable development changes for T000089-brown-peterson-task are documented here.

## [v0.1.0] - 2026-08-23

### Added

- Added the classic 48-trial Brown-Peterson retention schedule with six filled intervals and balanced decrement steps.
- Added deterministic consonant-trigram and three-digit-number generation with cross-trial overlap constraints.
- Added a generated 2-Hz metronome asset, Chinese participant interface, serial keyboard recall, and positional scoring.
- Added mode-aware human, QA, scripted-simulation, and sampler-simulation profiles.
- Added reference, parameter, stimulus, and paradigm-logic audits based on public full-text sources.
- Added a two-round, visually audited TaskBeacon task-flow figure covering all six retention intervals.

### Changed

- Adapted the historical spoken presentation to a 1.5-second computerized visual encoding screen while preserving material order and metronome pacing.

### Fixed

- Aligned QA timing scaling and scripted-simulation responder declarations with the TAPS v0.2.0 contracts.

### Verification

- Passed the task-build gate suite, TAPS validation (14/14), standard checks, QA, scripted simulation, and sampler simulation.
- Passed task-plot visual review in round 2 with correct stimulus content, timing, spacing, and scale.
- Passed the H000089 web-port checks, including source tests, authoring guard, TypeScript checking, production build, and browser correct/error/timeout execution.
