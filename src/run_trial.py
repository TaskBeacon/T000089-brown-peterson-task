from __future__ import annotations

from functools import partial
from typing import Any

from psyflow import StimUnit, next_trial_id, set_trial_context

from .utils import TrialSpec


def _set_context(
    unit: StimUnit,
    *,
    trial_id: int,
    block_id: str,
    spec: TrialSpec,
    phase: str,
    deadline: float,
    valid_keys: list[str],
    stim_id: str,
    extras: dict[str, Any] | None = None,
) -> None:
    set_trial_context(
        unit,
        trial_id=trial_id,
        phase=phase,
        deadline_s=deadline,
        valid_keys=valid_keys,
        block_id=block_id,
        condition_id=spec.condition_id,
        task_factors={**spec.to_dict(), "stage": phase, **(extras or {})},
        stim_id=stim_id,
    )


def run_trial(
    win,
    kb,
    settings,
    condition,
    stim_bank,
    trigger_runtime,
    block_id=None,
    block_idx=None,
):
    if not isinstance(condition, TrialSpec):
        raise TypeError("Brown-Peterson conditions must be scheduled TrialSpec objects")

    spec = condition
    trial_id = next_trial_id()
    block_name = str(block_id or "scored")
    make_unit = partial(StimUnit, win=win, kb=kb, runtime=trigger_runtime)
    data: dict[str, Any] = {
        "trial_id": trial_id,
        "subject_id": settings.subject_id,
        "run_mode": settings.run_mode,
        "phase": "recall",
        "block_id": block_name,
        "block_idx": int(block_idx or 0),
        "condition": spec.condition_id,
        "condition_id": spec.condition_id,
        **spec.to_dict(),
    }

    encoding_duration = float(settings.encoding_duration)
    encoding = make_unit(unit_label="encoding").add_stim(
        stim_bank.get_and_format("encoding_trigram", trigram=spec.trigram),
        stim_bank.get_and_format("encoding_number", start_number=spec.start_number),
        stim_bank.get_and_format("encoding_step", decrement=spec.decrement),
    )
    _set_context(
        encoding,
        trial_id=trial_id,
        block_id=block_name,
        spec=spec,
        phase="encoding",
        deadline=encoding_duration,
        valid_keys=[],
        stim_id="encoding_display",
    )
    encoding.show(
        duration=encoding_duration,
        onset_trigger=settings.triggers.get(f"encoding_{spec.retention_s}s"),
    ).to_dict(data)

    metronome = stim_bank.get("metronome_ticks")
    distractor = make_unit(unit_label="distractor").add_stim(
        stim_bank.get("counting_fixation"),
        metronome,
    )
    _set_context(
        distractor,
        trial_id=trial_id,
        block_id=block_name,
        spec=spec,
        phase="distractor",
        deadline=float(spec.retention_s),
        valid_keys=[],
        stim_id="counting_fixation_metronome",
    )
    distractor.show(
        duration=float(spec.retention_s),
        onset_trigger=settings.triggers.get(f"distractor_{spec.retention_s}s"),
    ).to_dict(data)

    # StimUnit.show starts audio on flip but does not stop a longer clip.
    metronome.stop()

    recall_keys = [str(key) for key in settings.recall_keys]
    recalled: list[str] = []
    position_correct: list[bool] = []
    response_rts: list[float | None] = []
    recall_timeout = False
    recall_window = float(settings.recall_window)

    for position, target_letter in enumerate(spec.trigram, start=1):
        remaining = recall_window - sum(v for v in response_rts if v is not None)
        if remaining <= 0:
            recall_timeout = True
            break
        recall = make_unit(unit_label=f"recall_position_{position}").add_stim(
            stim_bank.get("recall_cue"),
            stim_bank.get_and_format("recall_entry", position=position, typed=" ".join(recalled) or "_"),
        )
        _set_context(
            recall,
            trial_id=trial_id,
            block_id=block_name,
            spec=spec,
            phase="recall",
            deadline=remaining,
            valid_keys=recall_keys,
            stim_id="recall_entry",
            extras={
                "serial_position": position,
                "typed": "".join(recalled),
                "correct_key": target_letter.lower(),
            },
        )
        recall.capture_response(
            keys=recall_keys,
            correct_keys=[target_letter.lower()],
            duration=remaining,
            onset_trigger=settings.triggers.get("recall_cue") if position == 1 else None,
            response_trigger=settings.triggers.get("letter_response"),
            timeout_trigger=settings.triggers.get("recall_timeout"),
            terminate_on_response=True,
        ).to_dict(data)
        response = recall.get_state("response", None)
        rt = recall.get_state("rt", None)
        if response is None:
            recall_timeout = True
            break
        letter = str(response).upper()
        recalled.append(letter)
        position_correct.append(letter == target_letter)
        response_rts.append(float(rt) if isinstance(rt, (int, float)) else None)

    while len(position_correct) < 3:
        position_correct.append(False)
    response_text = "".join(recalled)
    letters_correct = sum(position_correct)
    exact_recall = response_text == spec.trigram
    data.update(
        recalled_trigram=response_text,
        response_letters=list(recalled),
        response_rts=list(response_rts),
        recall_latency_s=sum(response_rts) if response_rts and None not in response_rts else None,
        position_1_correct=position_correct[0],
        position_2_correct=position_correct[1],
        position_3_correct=position_correct[2],
        letters_correct=letters_correct,
        recall_complete=len(recalled) == 3,
        recall_timeout=recall_timeout,
        exact_recall=exact_recall,
        correct=exact_recall,
        outcome="correct" if exact_recall else ("timeout" if recall_timeout else "incorrect"),
    )

    if spec.is_practice:
        feedback_id = "feedback_correct" if exact_recall else "feedback_incorrect"
        feedback_duration = float(settings.feedback_duration)
        feedback = make_unit(unit_label="practice_feedback").add_stim(
            stim_bank.get_and_format(
                feedback_id,
                target=spec.trigram,
                response=response_text or "无作答",
            )
        )
        _set_context(
            feedback,
            trial_id=trial_id,
            block_id=block_name,
            spec=spec,
            phase="practice_feedback",
            deadline=feedback_duration,
            valid_keys=[],
            stim_id=feedback_id,
            extras={"exact_recall": exact_recall},
        )
        feedback.show(
            duration=feedback_duration,
            onset_trigger=settings.triggers.get(feedback_id),
        ).to_dict(data)

    iti_duration = float(settings.iti_duration)
    iti = make_unit(unit_label="iti").add_stim(stim_bank.get("fixation"))
    _set_context(
        iti,
        trial_id=trial_id,
        block_id=block_name,
        spec=spec,
        phase="iti",
        deadline=iti_duration,
        valid_keys=[],
        stim_id="fixation",
    )
    iti.show(duration=iti_duration, onset_trigger=settings.triggers.get("iti")).to_dict(data)
    return data
