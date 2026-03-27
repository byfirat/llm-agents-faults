import json
from pathlib import Path
import pandas as pd
from .config import DATA_DIR, OUTPUT_DIR, DEFAULT_CONFIG


def load_tasks() -> list[dict]:
    path = DATA_DIR / "tasks.json"
    if not path.exists():
        raise FileNotFoundError(f"tasks.json not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def load_config() -> dict:
    path = DATA_DIR / "config.json"
    if path.exists():
        loaded = json.loads(path.read_text(encoding="utf-8"))
        merged = DEFAULT_CONFIG.copy()
        merged.update(loaded)
        return merged
    return DEFAULT_CONFIG.copy()


def build_family_summary(df_results: pd.DataFrame) -> pd.DataFrame:
    family_summary_df = (
        df_results.groupby(["task_family", "system_type", "fault_type"], as_index=False)["success"]
        .mean()
        .sort_values(["task_family", "system_type", "fault_type"])
        .reset_index(drop=True)
    )
    family_summary_df["success"] = (family_summary_df["success"].astype(float) * 100).round(1)
    return family_summary_df


def save_results(df_results: pd.DataFrame, summary_df: pd.DataFrame, output_dir: Path | None = None) -> None:
    target_dir = output_dir or OUTPUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    failed_df = df_results[df_results["success"] == False].copy()
    family_summary_df = build_family_summary(df_results)
    df_results.to_csv(target_dir / "df_results.csv", index=False)
    summary_df.to_csv(target_dir / "summary_df.csv", index=False)
    failed_df.to_csv(target_dir / "failed_df.csv", index=False)
    family_summary_df.to_csv(target_dir / "family_summary_df.csv", index=False)
