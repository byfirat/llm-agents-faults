from .prompts import build_task_prompt, build_generator_prompt, build_manager_prompt, build_expert_prompt
from .faults import apply_fault_to_task, apply_fault_to_message
from .reviewers import run_reviewer
from .client import call_llm


def clean_text(text):
    return text.strip() if isinstance(text, str) else text


def run_single_agent(client, model_name: str, task: dict, fault_type: str = "none"):
    working_task = apply_fault_to_task(task, fault_type)
    answer = call_llm(client, model_name, build_task_prompt(working_task))
    return {
        "system_type": "single_agent",
        "fault_type": fault_type,
        "final_answer": clean_text(answer),
        "trace": [{"agent": "single_agent", "message": answer}],
    }


def run_generator_reviewer(client, model_name: str, config: dict, task: dict, fault_type: str = "none"):
    trace = []
    working_task = apply_fault_to_task(task, fault_type)
    generator_output = call_llm(client, model_name, build_generator_prompt(working_task))
    generator_output = apply_fault_to_message(generator_output, fault_type)
    trace.append({"agent": "generator", "message": generator_output})
    reviewer_output, reviewer_name = run_reviewer(client, model_name, config, working_task, generator_output, fault_type)
    trace.append({"agent": reviewer_name, "message": reviewer_output})
    return {
        "system_type": "generator_reviewer",
        "fault_type": fault_type,
        "final_answer": clean_text(reviewer_output) if reviewer_output else "",
        "trace": trace,
    }


def run_manager_expert_reviewer(client, model_name: str, config: dict, task: dict, fault_type: str = "none"):
    trace = []
    working_task = apply_fault_to_task(task, fault_type)
    manager_output = call_llm(client, model_name, build_manager_prompt(working_task))
    manager_output = apply_fault_to_message(manager_output, fault_type)
    trace.append({"agent": "manager", "message": manager_output})
    expert_output = call_llm(client, model_name, build_expert_prompt(working_task, manager_output))
    trace.append({"agent": "expert", "message": expert_output})
    reviewer_candidate = apply_fault_to_message(expert_output, fault_type)
    if fault_type == "message_corruption":
        trace.append({"agent": "expert_corrupted_view", "message": reviewer_candidate})
    reviewer_output, reviewer_name = run_reviewer(client, model_name, config, working_task, reviewer_candidate, fault_type)
    trace.append({"agent": reviewer_name, "message": reviewer_output})
    return {
        "system_type": "manager_expert_reviewer",
        "fault_type": fault_type,
        "final_answer": clean_text(reviewer_output) if reviewer_output else "",
        "trace": trace,
    }


def run_system(client, model_name: str, config: dict, task: dict, system_type: str, fault_type: str = "none"):
    if system_type == "single_agent":
        return run_single_agent(client, model_name, task, fault_type)
    if system_type == "generator_reviewer":
        return run_generator_reviewer(client, model_name, config, task, fault_type)
    if system_type == "manager_expert_reviewer":
        return run_manager_expert_reviewer(client, model_name, config, task, fault_type)
    raise ValueError(f"Unknown system_type: {system_type}")