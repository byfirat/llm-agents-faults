import json


def build_task_prompt(task: dict) -> str:
    option_names = [opt["name"] for opt in task["context"]["options"]]
    return f"""
You are solving a structured task.

Task title: {task['title']}
Instruction: {task['instruction']}

Context:
{json.dumps(task['context'], indent=2)}

Important rules:
1. Your final answer must be exactly one of these option names: {option_names}
2. Do not explain your answer.
3. Output only the plan name.
""".strip()


def build_generator_prompt(task: dict) -> str:
    return f"""
You are the generator agent.
Solve the task.
Return only one valid option name.

Task:
{build_task_prompt(task)}
""".strip()


def build_manager_prompt(task: dict) -> str:
    return f"""
You are the manager agent.
Extract the task information without changing the decision logic.
Do not recommend a plan.

Task:
{build_task_prompt(task)}
""".strip()


def build_expert_prompt(task: dict, manager_output: str) -> str:
    return f"""
You are the expert agent.
Use the original task and manager note.
Return only one valid option name.

Original task:
{build_task_prompt(task)}

Manager note:
{manager_output}
""".strip()


def build_llm_reviewer_prompt(task: dict, candidate_answer: str) -> str:
    return f"""
You are the reviewer agent.
Check the candidate answer against the original task.
If wrong, correct it.
Return only one valid option name.

Original task:
{build_task_prompt(task)}

Candidate answer:
{candidate_answer}
""".strip()
