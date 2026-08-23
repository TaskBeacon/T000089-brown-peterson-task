from __future__ import annotations

import random
from dataclasses import asdict, dataclass
from typing import Any, Iterable


CONSONANTS = tuple("BCDFGHJKLMNPQRSTVWXZ")


@dataclass(frozen=True)
class TrialSpec:
    condition_id: str
    retention_s: int
    decrement: int
    trigram: str
    start_number: int
    item_id: str
    is_practice: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _candidate_trigrams() -> list[str]:
    return [
        first + second + third
        for first in CONSONANTS
        for second in CONSONANTS
        for third in CONSONANTS
        if len({first, second, third}) == 3
    ]


def _trigram_sequence(count: int, rng: random.Random) -> list[str]:
    candidates = _candidate_trigrams()
    rng.shuffle(candidates)
    chosen: list[str] = []
    while len(chosen) < int(count):
        previous = set(chosen[-1]) if chosen else set()
        next_index = next(
            (
                index
                for index, value in enumerate(candidates)
                if value not in chosen and previous.isdisjoint(value)
            ),
            None,
        )
        if next_index is None:
            raise RuntimeError("Unable to construct non-overlapping trigram sequence")
        chosen.append(candidates.pop(next_index))
    return chosen


def generate_session_schedule(
    *,
    total_blocks: int,
    retention_intervals: Iterable[int],
    seed: int,
) -> list[TrialSpec]:
    intervals = [int(value) for value in retention_intervals]
    if intervals != [3, 6, 9, 12, 15, 18]:
        raise ValueError("Classic Brown-Peterson schedule requires 3, 6, 9, 12, 15, and 18 seconds")
    if int(total_blocks) % 2:
        raise ValueError("An even block count is required to balance decrement 3 and 4")

    rng = random.Random(int(seed))
    total_trials = int(total_blocks) * len(intervals)
    trigrams = _trigram_sequence(total_trials, rng)
    start_numbers = rng.sample(range(300, 1000), total_trials)
    schedule: list[TrialSpec] = []
    item_index = 0

    for block_index in range(int(total_blocks)):
        block_intervals = list(intervals)
        rng.shuffle(block_intervals)
        for retention_s in block_intervals:
            interval_index = intervals.index(retention_s)
            decrement = 3 if (block_index + interval_index) % 2 == 0 else 4
            schedule.append(
                TrialSpec(
                    condition_id=f"retention_{retention_s}s_step_{decrement}",
                    retention_s=retention_s,
                    decrement=decrement,
                    trigram=trigrams[item_index],
                    start_number=start_numbers[item_index],
                    item_id=f"bp_{item_index + 1:03d}",
                )
            )
            item_index += 1

    validate_schedule(schedule, total_blocks=int(total_blocks), intervals=intervals)
    return schedule


def generate_practice_schedule(*, seed: int) -> list[TrialSpec]:
    rng = random.Random(int(seed))
    trigrams = _trigram_sequence(2, rng)
    numbers = rng.sample(range(300, 1000), 2)
    return [
        TrialSpec("practice_3s_step_3", 3, 3, trigrams[0], numbers[0], "practice_01", True),
        TrialSpec("practice_6s_step_4", 6, 4, trigrams[1], numbers[1], "practice_02", True),
    ]


def use_prebuilt_schedule(
    n_trials: int,
    condition_labels: list[Any],
    *,
    seed: int,
    schedule: list[TrialSpec],
) -> list[TrialSpec]:
    del condition_labels, seed
    if len(schedule) != int(n_trials):
        raise ValueError(f"Expected {n_trials} prebuilt trials, received {len(schedule)}")
    return list(schedule)


def validate_schedule(schedule: list[TrialSpec], *, total_blocks: int, intervals: list[int]) -> None:
    expected_total = int(total_blocks) * len(intervals)
    if len(schedule) != expected_total:
        raise ValueError(f"Expected {expected_total} scored trials, built {len(schedule)}")
    if len({item.trigram for item in schedule}) != len(schedule):
        raise ValueError("Scored trigrams must be unique")
    if len({item.start_number for item in schedule}) != len(schedule):
        raise ValueError("Starting numbers must be unique")
    if any(set(left.trigram) & set(right.trigram) for left, right in zip(schedule, schedule[1:])):
        raise ValueError("Successive scored trigrams must not share letters")
    for block_index in range(int(total_blocks)):
        block = schedule[block_index * len(intervals) : (block_index + 1) * len(intervals)]
        if sorted(item.retention_s for item in block) != intervals:
            raise ValueError(f"Block {block_index + 1} does not contain every retention interval")
        if sorted(item.decrement for item in block) != [3, 3, 3, 4, 4, 4]:
            raise ValueError(f"Block {block_index + 1} is not balanced across decrement steps")
    for retention_s in intervals:
        subset = [item for item in schedule if item.retention_s == retention_s]
        if sum(item.decrement == 3 for item in subset) != len(subset) // 2:
            raise ValueError(f"Retention {retention_s}s is not balanced across decrement steps")


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    scored = [row for row in rows if not bool(row.get("is_practice"))]
    exact = [row for row in scored if bool(row.get("exact_recall"))]
    position_total = sum(int(row.get("letters_correct", 0)) for row in scored)
    by_interval = {
        interval: (
            sum(bool(row.get("exact_recall")) for row in scored if int(row.get("retention_s", 0)) == interval)
            / max(1, sum(int(row.get("retention_s", 0)) == interval for row in scored))
        )
        for interval in (3, 6, 9, 12, 15, 18)
    }
    return {
        "completed": len(scored),
        "exact_accuracy": len(exact) / len(scored) if scored else 0.0,
        "position_accuracy": position_total / (3 * len(scored)) if scored else 0.0,
        "timeouts": sum(bool(row.get("recall_timeout")) for row in scored),
        "accuracy_3s": by_interval[3],
        "accuracy_6s": by_interval[6],
        "accuracy_9s": by_interval[9],
        "accuracy_12s": by_interval[12],
        "accuracy_15s": by_interval[15],
        "accuracy_18s": by_interval[18],
    }
