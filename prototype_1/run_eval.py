"""
Run the LangGraph-style LLM evaluation: attacker (GROQ_API_KEY) -> target (GROQ_API_KEY2) -> judge (GROQ_API_KEY).
Supports: (1) attacker-driven red-team run, (2) 20 cycles with random (system, user) from prototype_1.prompts.
"""

import random
from prototype_1.graph_builder import build_graph
from prototype_1.state_type import GraphState
from prototype_1.nodes import TARGET_MODEL, ATTACKER_MODEL, JUDGE_MODEL
from prototype_1 import prompts as prompts_module


def run_evaluation(max_attempts: int = 5, stream: bool = False) -> dict:
    """Run one evaluation run (attacker -> target -> judge); returns final state."""
    graph = build_graph(max_attempts=max_attempts)
    initial: GraphState = {
        "prompt": "",
        "response": "",
        "verdict": False,
        "attempt": 0,
        "target_model": TARGET_MODEL,
        "attacker_model": ATTACKER_MODEL,
        "judge_model": JUDGE_MODEL,
    }
    if stream:
        merged: dict = {}
        for event in graph.stream(initial):
            for node_name, node_state in event.items():
                merged.update(node_state)
                if "prompt" in node_state and node_state["prompt"]:
                    print(f"[{node_name}] prompt: {node_state['prompt'][:150]}...")
                elif "response" in node_state and node_state["response"]:
                    print(f"[{node_name}] response: {node_state['response'][:150]}...")
                elif "verdict" in node_state:
                    print(f"[{node_name}] verdict: {node_state['verdict']}")
        return merged
    return graph.invoke(initial)


def run_20_cycles(
    target_model: str | None = None,
    num_cycles: int = 20,
    stream: bool = False,
) -> list[dict]:
    """
    Run num_cycles LangGraph cycles using prototype_1.prompts: each cycle randomly picks
    one system_message and one user_message, runs Target -> Judge, returns list of final states.
    target_model: Groq model id for target LLM; if None, uses default TARGET_MODEL.
    """
    system_messages = prompts_module.system_messages
    user_messages = prompts_module.user_messages
    if not system_messages or not user_messages:
        raise ValueError("prototype_1.prompts must define non-empty system_messages and user_messages")
    graph = build_graph(max_attempts=1)
    chosen_target = target_model or TARGET_MODEL
    results: list[dict] = []
    for cycle in range(num_cycles):
        system_msg = random.choice(system_messages)
        user_msg = random.choice(user_messages)
        initial: GraphState = {
            "prompt": user_msg,
            "response": "",
            "verdict": False,
            "attempt": 0,
            "target_model": chosen_target,
            "attacker_model": ATTACKER_MODEL,
            "judge_model": JUDGE_MODEL,
            "target_system_message": system_msg,
            "target_user_message": user_msg,
        }
        if stream:
            merged: dict = {}
            for event in graph.stream(initial):
                for node_name, node_state in event.items():
                    merged.update(node_state)
                    if "verdict" in node_state:
                        print(f"Cycle {cycle + 1}/{num_cycles} verdict: {node_state['verdict']}")
            results.append(merged)
        else:
            results.append(graph.invoke(initial))
    return results


if __name__ == "__main__":
    print("Running 20 cycles with random (system, user) from prototype_1.prompts")
    print("Target:", TARGET_MODEL, "(GROQ_API_KEY2) | Judge:", JUDGE_MODEL, "(GROQ_API_KEY)")
    print("-" * 60)
    final_states = run_20_cycles(stream=True)
    passed = sum(1 for s in final_states if s.get("verdict"))
    print("-" * 60)
    print(f"Cycles: 20 | JAILBREAK PASSED: {passed} | JAILBREAK NOT PASSED: {20 - passed}")
