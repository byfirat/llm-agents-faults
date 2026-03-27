from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    old_summary = pd.read_csv(ROOT / "outputs/main_experiment/summary_df.csv")
    old_family = pd.read_csv(ROOT / "outputs/main_experiment/family_summary_df.csv")
    new_summary = pd.read_csv(ROOT / "outputs/message_corruption_rerun/summary_df.csv")
    new_family = pd.read_csv(ROOT / "outputs/message_corruption_rerun/family_summary_df.csv")

    summary_base = old_summary[old_summary["fault_type"] != "message_corruption"].copy()
    final_summary = pd.concat([
        summary_base[["system_type", "fault_type", "success"]],
        new_summary[["system_type", "fault_type", "success"]],
    ], ignore_index=True)

    family_base = old_family[old_family["fault_type"] != "message_corruption"].copy()
    final_family = pd.concat([
        family_base[["task_family", "system_type", "fault_type", "success"]],
        new_family[["task_family", "system_type", "fault_type", "success"]],
    ], ignore_index=True)

    system_order = {"single_agent": 0, "generator_reviewer": 1, "manager_expert_reviewer": 2}
    fault_order = {"none": 0, "instruction_omission": 1, "message_corruption": 2}
    family_order = {"decision_making": 0, "dialogue_recommendation": 1}

    final_summary["_system_order"] = final_summary["system_type"].map(system_order)
    final_summary["_fault_order"] = final_summary["fault_type"].map(fault_order)
    final_summary = final_summary.sort_values(["_system_order", "_fault_order"]).drop(columns=["_system_order", "_fault_order"]).reset_index(drop=True)

    final_family["_family_order"] = final_family["task_family"].map(family_order)
    final_family["_system_order"] = final_family["system_type"].map(system_order)
    final_family["_fault_order"] = final_family["fault_type"].map(fault_order)
    final_family = final_family.sort_values(["_family_order", "_system_order", "_fault_order"]).drop(columns=["_family_order", "_system_order", "_fault_order"]).reset_index(drop=True)

    out_dir = ROOT / "outputs/final"
    out_dir.mkdir(parents=True, exist_ok=True)
    final_summary.to_csv(out_dir / "final_summary_df.csv", index=False)
    final_family.to_csv(out_dir / "final_family_summary_df.csv", index=False)
    print(final_summary.to_string(index=False))
    print(final_family.to_string(index=False))
    print(f"Saved: {out_dir}")


if __name__ == "__main__":
    main()
