from .prompts import build_llm_reviewer_prompt
from .client import call_llm


def price_rank(price: str) -> int:
    ranks = {"low": 1, "medium": 2, "high": 3}
    return ranks.get(str(price).lower(), 999)


def symbolic_decision_reviewer(task: dict):
    context = task["context"]
    options = context["options"]
    required_needs = [n.lower() for n in context.get("needs", [])]
    valid_options = []
    for opt in options:
        features = [f.lower() for f in opt.get("features", [])]
        if all(need in features for need in required_needs):
            valid_options.append(opt)
    if not valid_options:
        return None
    valid_options = sorted(valid_options, key=lambda x: price_rank(x["price"]))
    return valid_options[0]["name"]


def run_reviewer(client, model_name: str, config: dict, task: dict, candidate_answer: str, fault_type: str = "none"):
    use_symbolic = (
        task["task_family"] == "decision_making"
        and config["use_symbolic_reviewer_for_decision_making"]
        and fault_type != "message_corruption"
    )
    if use_symbolic:
        return symbolic_decision_reviewer(task), "reviewer_symbolic"
    reviewer_output = call_llm(client, model_name, build_llm_reviewer_prompt(task, candidate_answer))
    return reviewer_output, "reviewer"
