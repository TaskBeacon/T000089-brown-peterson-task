from __future__ import annotations

from contextlib import nullcontext
from functools import partial
from pathlib import Path

import pandas as pd
from psychopy import core
from psyflow import (
    BlockUnit,
    StimBank,
    StimUnit,
    SubInfo,
    TaskRunOptions,
    TaskSettings,
    context_from_config,
    initialize_exp,
    initialize_triggers,
    load_config,
    parse_task_run_options,
    runtime_context,
)

from src.run_trial import run_trial
from src.utils import (
    generate_practice_schedule,
    generate_session_schedule,
    summarize,
    use_prebuilt_schedule,
)


MODES = ("human", "qa", "sim")
DEFAULT_CONFIG_BY_MODE = {
    "human": "config/config.yaml",
    "qa": "config/config_qa.yaml",
    "sim": "config/config_scripted_sim.yaml",
}


def _continue_screen(bank, stim_id: str, win, kb, triggers) -> None:
    StimUnit(stim_id, win, kb, runtime=triggers).add_stim(
        bank.get(stim_id)
    ).wait_and_continue()


def run(options: TaskRunOptions) -> None:
    root = Path(__file__).resolve().parent
    config = load_config(str(options.config_path))
    output_dir, scope, context = None, nullcontext(), None
    if options.mode in ("qa", "sim"):
        context = context_from_config(task_dir=root, config=config, mode=options.mode)
        output_dir, scope = context.output_dir, runtime_context(context)

    with scope:
        if options.mode == "qa":
            subject = {"subject_id": "qa"}
        elif options.mode == "sim":
            subject = {"subject_id": str(context.session.participant_id or "sim089")}
        else:
            subject = SubInfo(config["subform_config"]).collect()

        settings = TaskSettings.from_dict(config["task_config"])
        settings.add_subinfo(subject)
        settings.run_mode = options.mode
        if output_dir is not None:
            settings.save_path = str(output_dir)
        if output_dir is not None:
            output_dir.mkdir(parents=True, exist_ok=True)
            settings.res_file = str(output_dir / f"{options.mode}_trace.csv")
            settings.log_file = str(output_dir / f"{options.mode}_psychopy.log")
            settings.json_file = str(output_dir / f"{options.mode}_settings.json")

        settings.triggers = config["trigger_config"]
        triggers = (
            initialize_triggers(mock=True)
            if options.mode in ("qa", "sim")
            else initialize_triggers(config)
        )
        win, kb = initialize_exp(settings)
        bank = StimBank(win, config["stim_config"]).preload_all()
        settings.save_to_json()
        triggers.send(settings.triggers.get("experiment_start"))

        _continue_screen(bank, "instruction_general", win, kb, triggers)
        rows: list[dict] = []
        practice_plan = generate_practice_schedule(seed=int(settings.plan_seed) + 101)
        practice = (
            BlockUnit(
                block_id="practice",
                block_idx=0,
                settings=settings,
                window=win,
                keyboard=kb,
                n_trials=len(practice_plan),
                seed=int(settings.plan_seed) + 101,
            )
            .generate_conditions(
                func=use_prebuilt_schedule,
                n_trials=len(practice_plan),
                condition_labels=list(settings.conditions),
                schedule=practice_plan,
            )
            .on_start(lambda _: triggers.send(settings.triggers.get("block_start")))
            .on_end(lambda _: triggers.send(settings.triggers.get("block_end")))
            .run_trial(
                partial(
                    run_trial,
                    stim_bank=bank,
                    trigger_runtime=triggers,
                    block_id="practice",
                    block_idx=-1,
                )
            )
        )
        practice.to_dict(rows)

        _continue_screen(bank, "scored_instruction", win, kb, triggers)
        total_blocks = int(settings.total_blocks)
        trials_per_block = int(settings.trial_per_block)
        session_plan = generate_session_schedule(
            total_blocks=total_blocks,
            retention_intervals=list(settings.retention_intervals_s),
            seed=int(settings.plan_seed),
        )

        for block_index in range(total_blocks):
            start = block_index * trials_per_block
            block_plan = session_plan[start : start + trials_per_block]
            block = (
                BlockUnit(
                    block_id=f"block_{block_index + 1:02d}",
                    block_idx=block_index,
                    settings=settings,
                    window=win,
                    keyboard=kb,
                    n_trials=trials_per_block,
                    seed=int(settings.plan_seed) + block_index * 1009,
                )
                .generate_conditions(
                    func=use_prebuilt_schedule,
                    n_trials=trials_per_block,
                    condition_labels=list(settings.conditions),
                    schedule=block_plan,
                )
                .on_start(lambda _: triggers.send(settings.triggers.get("block_start")))
                .on_end(lambda _: triggers.send(settings.triggers.get("block_end")))
                .run_trial(
                    partial(
                        run_trial,
                        stim_bank=bank,
                        trigger_runtime=triggers,
                        block_id=f"block_{block_index + 1:02d}",
                        block_idx=block_index,
                    )
                )
            )
            block_rows: list[dict] = []
            block.to_dict(block_rows)
            rows.extend(block_rows)

            if block_index < total_blocks - 1:
                block_summary = summarize(block_rows)
                StimUnit("block_break", win, kb, runtime=triggers).add_stim(
                    bank.get_and_format(
                        "block_break",
                        block_num=block_index + 1,
                        total_blocks=total_blocks,
                        accuracy=block_summary["exact_accuracy"],
                    )
                ).wait_and_continue()

        summary = summarize(rows)
        StimUnit("good_bye", win, kb, runtime=triggers).add_stim(
            bank.get_and_format("good_bye", **summary)
        ).wait_and_continue(terminate=True)

        triggers.send(settings.triggers.get("experiment_end"))
        pd.DataFrame(rows).to_csv(settings.res_file, index=False)
        triggers.close()
        core.quit()


def main() -> None:
    run(
        parse_task_run_options(
            task_root=Path(__file__).resolve().parent,
            description="Run the Brown-Peterson Task",
            default_config_by_mode=DEFAULT_CONFIG_BY_MODE,
            modes=MODES,
        )
    )


if __name__ == "__main__":
    main()
