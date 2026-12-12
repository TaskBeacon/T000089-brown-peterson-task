from pathlib import Path
import wave
from src.utils import generate_session_schedule, summarize


def test_materials():
    plans = generate_session_schedule(total_blocks=8, retention_intervals=[3,6,9,12,15,18], seed=89089)
    assert (plans[0].trigram, plans[0].start_number, plans[0].retention_s) == ("XMZ",367,18)
    assert len({p.trigram for p in plans}) == 48
    with wave.open(str(Path("assets/audio/metronome_2hz_18s.wav"))) as sound:
        assert sound.getnframes() == sound.getframerate() * 18


def test_position_credit_survives_timeout():
    rows = [dict(is_practice=True, letters_correct=3, exact_recall=True),
            dict(is_practice=False, letters_correct=2, exact_recall=False,
                 retention_s=3, recall_timeout=True)]
    result = summarize(rows)
    assert result["exact_accuracy"] == 0
    assert result["position_accuracy"] == 2/3
    assert result["timeouts"] == 1


def test_sampler_uses_logical_recall_phase_even_for_position_labels():
    from types import SimpleNamespace
    from random import Random
    from responders.task_sampler import ScriptedResponder, TaskSamplerResponder

    obs = SimpleNamespace(valid_keys=["b", "x"], phase="recall_position_1", trial_id=1,
                          task_factors={"stage":"recall", "correct_key":"x", "serial_position":1})
    sampler = TaskSamplerResponder(exact_recall_rate=1.0, timeout_rate=0.0)
    sampler.start_session(None, Random(7))
    assert ScriptedResponder().act(obs).key == sampler.act(obs).key == "x"
