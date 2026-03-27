from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from llm_agents_faults.client import get_client
from llm_agents_faults.io_utils import load_tasks, load_config, save_results
from llm_agents_faults.experiments import run_experiments


def main():
    tasks = load_tasks()
    config = load_config()
    client = get_client()
    df_results, summary_df = run_experiments(client, config["model_name"], tasks, config)
    out_dir = ROOT / "outputs" / "main_experiment"
    save_results(df_results, summary_df, out_dir)
    print(summary_df.to_string(index=False))
    print(f"Saved: {out_dir}")


if __name__ == "__main__":
    main()
