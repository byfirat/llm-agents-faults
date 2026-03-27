from __future__ import annotations

import json
import pandas as pd

from .systems import run_system


def evaluate_result(task: dict, final_answer: str) -> bool:
    gold = str(task.get("gold_answer", "")).strip().lower()
    predicted = str(final_answer).strip().lower()
    return predicted == gold


def get_faults_for_system(system_type: str, active_faults: list[str]) -> list[str]:
    if system_type == "single_agent":
        return [fault for fault in active_faults if fault in ("none", "instruction_omission")]
    return active_faults


def run_experiments(client, model_name: str, tasks: list[dict], config: dict):
    rows: list[dict] = []

    active_systems = config.get("active_systems", [])
    active_faults = config.get("active_faults", [])
    num_repeats = int(config.get("num_repeats", 1))

    for task in tasks:
        for system_type in active_systems:
            faults = get_faults_for_system(system_type, active_faults)

            for fault_type in faults:
                for repeat_id in range(1, num_repeats + 1):
                    result = run_system(
                        client=client,
                        model_name=model_name,
                        config=config,
                        task=task,
                        system_type=system_type,
                        fault_type=fault_type,
                    )

                    final_answer = result.get("final_answer", "")
                    success = evaluate_result(task, final_answer)

                    rows.append(
                        {
                            "task_id": task.get("task_id"),
                            "task_family": task.get("task_family"),
                            "title": task.get("title"),
                            "system_type": system_type,
                            "fault_type": fault_type,
                            "repeat_id": repeat_id,
                            "gold_answer": task.get("gold_answer"),
                            "final_answer": final_answer,
                            "success": success,
                            "primary_error_label": "none" if success else "unlabeled",
                            "secondary_error_label": "none",
                            "trace": json.dumps(result.get("trace", []), ensure_ascii=False),
                        }
                    )

    df_results = pd.DataFrame(rows)

    if df_results.empty:
        summary_df = pd.DataFrame(columns=["system_type", "fault_type", "success"])
        return df_results, summary_df

    summary_df = (
        df_results.groupby(["system_type", "fault_type"], as_index=False)["success"]
        .mean()
        .sort_values(["system_type", "fault_type"])
        .reset_index(drop=True)
    )
    summary_df["success"] = (summary_df["success"] * 100).round(1)

    return df_results, summary_df