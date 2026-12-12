from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from psyflow.sim.contracts import Action, Feedback, Observation, SessionInfo


class ScriptedResponder:
    def start_session(self, session: SessionInfo, rng: Any) -> None:
        return None

    def on_feedback(self, feedback: Feedback) -> None:
        return None

    def end_session(self) -> None:
        return None

    def act(self, observation: Observation) -> Action:
        keys = [str(value) for value in observation.valid_keys]
        if not keys:
            return Action(key=None, rt_s=None)
        if observation.task_factors.get("stage", observation.phase) == "recall":
            target = str(observation.task_factors.get("correct_key", ""))
            if target in keys:
                return Action(key=target, rt_s=0.04)
        return Action(key="space" if "space" in keys else keys[0], rt_s=0.10)


@dataclass
class TaskSamplerResponder:
    exact_recall_rate: float = 0.72
    timeout_rate: float = 0.05
    rt_mean_s: float = 0.42
    _rng: Any = field(default=None, init=False, repr=False)
    _trial_modes: dict[str, str] = field(default_factory=dict, init=False, repr=False)

    def start_session(self, session: SessionInfo, rng: Any) -> None:
        self._rng = rng

    def on_feedback(self, feedback: Feedback) -> None:
        return None

    def end_session(self) -> None:
        self._rng = None
        self._trial_modes.clear()

    def _random(self) -> float:
        return float(self._rng.random()) if self._rng is not None else 0.5

    def act(self, observation: Observation) -> Action:
        keys = [str(value) for value in observation.valid_keys]
        if not keys:
            return Action(key=None, rt_s=None)
        if observation.task_factors.get("stage", observation.phase) != "recall":
            return Action(key="space" if "space" in keys else keys[0], rt_s=0.10)

        trial_id = str(observation.trial_id)
        if trial_id not in self._trial_modes:
            roll = self._random()
            if roll < float(self.timeout_rate):
                self._trial_modes[trial_id] = "timeout"
            elif roll < float(self.timeout_rate) + float(self.exact_recall_rate):
                self._trial_modes[trial_id] = "correct"
            else:
                self._trial_modes[trial_id] = "error"

        mode = self._trial_modes[trial_id]
        position = int(observation.task_factors.get("serial_position", 1))
        target = str(observation.task_factors.get("correct_key", ""))
        if mode == "timeout" and position == 1:
            return Action(key=None, rt_s=None)
        if mode == "error" and position == 1:
            alternatives = [key for key in keys if key != target]
            target = alternatives[0] if alternatives else target
        return Action(key=target if target in keys else keys[0], rt_s=float(self.rt_mean_s))
