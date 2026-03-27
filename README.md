# Failure Analysis of Multi-Agent LLM Systems Under Controlled Instruction Omission and Message Corruption

This repository contains the experiment code and paper artifacts for the study on failure analysis in single-agent and multi-agent LLM systems under controlled task-level and communication-level perturbations.

## What this repository contains

The repository serves two purposes:

1. **Reproduction of the paper workflow** using the same task set, architecture definitions, and perturbation logic.
2. **Archival proof of the paper results** through final paper artifacts, including merged summary tables, final figures, and the manually labeled failure-analysis file used to build Table 4.

## Evaluated systems

The experiments compare three architectures built on the same base model (`gpt-4.1-mini` by default):

- **single_agent**
- **generator_reviewer**
- **manager_expert_reviewer**

## Controlled perturbations

Two perturbations are used:

- **instruction_omission**: removes one critical task element before processing
  - decision-making tasks: the first required need is removed
  - dialogue-recommendation tasks: the customer objection is removed
- **message_corruption**: applies deterministic corruption to intermediate agent messages using safe label/value swaps

## Repository structure

```text
llm-agents-faults-local/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── data/
│   ├── tasks.json
│   └── config.example.json
├── artifacts/
│   ├── annotations/
│   │   └── final_failed_df_labeled_final.csv
│   └── paper_results/
│       ├── final_summary_df.csv
│       ├── final_family_summary_df.csv
│       ├── table4_failure_distribution_final.csv
│       ├── figure2_main_experiment_accuracy_final.png
│       ├── figure2_main_experiment_accuracy_final.pdf
│       ├── figure3_task_family_grouped_final.png
│       └── figure3_task_family_grouped_final.pdf
├── outputs/
│   └── .gitkeep
├── scripts/
│   ├── run_main_experiment.py
│   ├── run_message_corruption_only.py
│   ├── merge_final_summaries.py
│   └── build_table4_from_annotations.py
└── src/
    └── llm_agents_faults/
        ├── __init__.py
        ├── client.py
        ├── config.py
        ├── io_utils.py
        ├── prompts.py
        ├── faults.py
        ├── reviewers.py
        ├── systems.py
        └── experiments.py
```

## Setup

Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file from the example and add your API key:

```bash
cp .env.example .env
```

`.env` should contain:

```env
OPENAI_API_KEY=your_api_key_here
```

## Running the paper workflow

### Step 1. Run the main experiment

This generates the main experiment outputs for:
- `single_agent`: no fault + instruction omission
- `generator_reviewer`: no fault + instruction omission + message corruption
- `manager_expert_reviewer`: no fault + instruction omission + message corruption

```bash
python scripts/run_main_experiment.py
```

Outputs are written to:

```text
outputs/main_experiment/
```

### Step 2. Re-run corrected message corruption

The paper uses a corrected message-corruption implementation. Re-run only the communication-corruption conditions:

```bash
python scripts/run_message_corruption_only.py
```

Outputs are written to:

```text
outputs/message_corruption_rerun/
```

### Step 3. Merge the final summaries

This keeps the no-fault and instruction-omission results from the main experiment and replaces the old message-corruption rows with the corrected rerun:

```bash
python scripts/merge_final_summaries.py
```

Outputs are written to:

```text
outputs/final/
```


### Step 4. Rebuild Table 4 from the final labeled annotations

The paper's failure-type distribution is built from the final manually labeled annotation file included in the repository:

```bash
python scripts/build_table4_from_annotations.py
```

## Included paper artifacts

The repository already includes the final paper artifacts in `artifacts/paper_results/`:

- final merged overall summary
- final merged task-family summary
- final Table 4 distribution


The final manually labeled failure-analysis file used for Table 4 is stored in:

```text
artifacts/annotations/final_failed_df_labeled_final.csv
```

## Notes on reproducibility

Because the experiments use a live API model, exact rerun values can vary slightly across time or API-side updates. However, this repository contains:

- the exact task set
- the exact architecture logic
- the exact corrected perturbation logic
- the final paper artifacts used in the manuscript

For that reason, the repository functions both as a runnable experiment package and as an archival proof bundle for the published paper results.
