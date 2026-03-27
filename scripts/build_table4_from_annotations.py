from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    input_path = ROOT / "artifacts/annotations/final_failed_df_labeled_final.csv"
    output_path = ROOT / "outputs/final/table4_failure_distribution_final.csv"

    df = pd.read_csv(input_path)
    counts_df = (
        df.groupby("primary_error_label", as_index=False)
        .size()
        .rename(columns={"size": "count", "primary_error_label": "Primary failure type"})
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    counts_df.to_csv(output_path, index=False)
    print(counts_df.to_string(index=False))
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
