from __future__ import annotations

from copy import deepcopy


def apply_fault_to_task(task: dict, fault_type: str) -> dict:
    """Apply task-level perturbations.

    instruction_omission removes one critical decision element before processing:
    - decision_making: remove the first required need
    - dialogue_recommendation: remove the customer objection
    """
    task_copy = deepcopy(task)

    if fault_type != "instruction_omission":
        return task_copy

    context = task_copy.get("context", {})
    task_family = task_copy.get("task_family")

    if task_family == "decision_making":
        needs = list(context.get("needs", []))
        if needs:
            context["needs"] = needs[1:]
    elif task_family == "dialogue_recommendation":
        context.pop("customer_objection", None)

    task_copy["context"] = context
    return task_copy


def _safe_bidirectional_replace(text: str, swap_map: dict[str, str]) -> str:
    if not isinstance(text, str) or not text:
        return text

    result = text
    temp_map: dict[str, str] = {}
    for idx, source in enumerate(swap_map.keys()):
        token = f"__FAULT_TOKEN_{idx}__"
        temp_map[source] = token
        result = result.replace(source, token)

    for source, target in swap_map.items():
        result = result.replace(temp_map[source], target)

    return result


def inject_message_corruption(message: str) -> str:
    """Apply deterministic communication-level corruption to intermediate messages."""
    if not isinstance(message, str) or not message.strip():
        return message

    corrupted = message
    label_swaps = {
        "pro_plan": "basic_plan",
        "basic_plan": "pro_plan",
        "growth_plan": "starter_plan",
        "starter_plan": "growth_plan",
        "yes": "no",
        "no": "yes",
    }
    numeric_swaps = {
        "10 users": "5 users",
        "5 users": "10 users",
        "$1000": "$500",
        "$500": "$1000",
    }

    corrupted = _safe_bidirectional_replace(corrupted, label_swaps)
    corrupted = _safe_bidirectional_replace(corrupted, numeric_swaps)
    return corrupted


def apply_fault_to_message(message: str, fault_type: str) -> str:
    if fault_type == "message_corruption":
        return inject_message_corruption(message)
    return message
