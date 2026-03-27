from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = ROOT_DIR / "outputs"
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_CONFIG = {
    "model_name": "gpt-4.1-mini",
    "active_systems": [
        "single_agent",
        "generator_reviewer",
        "manager_expert_reviewer",
    ],
    "active_faults": [
        "none",
        "instruction_omission",
        "message_corruption",
    ],
    "use_symbolic_reviewer_for_decision_making": True,
    "num_repeats": 5,
}
