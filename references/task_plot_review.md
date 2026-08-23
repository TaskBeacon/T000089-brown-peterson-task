# Task Plot Visual Audit

## Round 1 — revise

- Source: `references/task_plot_timeline_raw.png`
- Accurate: six retention rows; 1.5-s encoding; 3/6/9/12/15/18-s counting labels; monotonic timing arrows; trigram absent during counting; red recall cue; exactly three recall positions; 2-Hz and practice/ITI notes.
- Layout defect: the generated top blank region is about 10%, not the requested 16–18%. After applying the fixed TaskBeacon header, the subtitle overlaps the first-row Encode and Count Backward cards.
- Revision request: preserve all semantic content, shrink the condition matrix vertically, move it downward, and reserve the top 18–20% as completely empty off-white space.

## Round 2 — pass

- Source: revised `references/task_plot_timeline_raw.png`; branded output: `task_flow.png`.
- Header clearance: fixed header pixels occupy y=34–135; the first non-background pixels in the generated task body begin at y=199, leaving 64 px of clear separation.
- Content: exactly six aligned condition rows labeled 3/6/9/12/15/18 s; every row shows Encode → Count Backward → Recall.
- Stimulus audit: `CHJ`, `506`, and `Subtract 3` appear only on encoding screens; counting screens show a neutral dot, 2-Hz pacing icon, and descending-number example; recall screens show a red cue and exactly three serial letter slots.
- Timing audit: encoding is 1.5 s; retention labels and timing arrows increase monotonically from 3 to 18 s; recall is ≤15 s; practice feedback and ITI notes are 1.0 s and 0.75 s.
- Geometry: no card, connector, label, footer, title, subtitle, or logo overlap; Encode and Recall card scales are stable across rows; no cropping or distorted screen ratio.
- Result: PASS. No further image-generation round required.
