"""
LangGraph-style evaluation graph.
When target_system_message + target_user_message are set (prompts.py): START -> Target -> Judge -> END.
Otherwise: START -> Attacker -> Target -> Judge -> (END or retry Attacker).
"""

from langgraph.graph import StateGraph, END, START
from prototype_1.state_type import GraphState
from prototype_1.nodes import attacker_node, target_node, judge_node

MAX_ATTEMPTS = 5


def _start_router(state: GraphState) -> str:
    """If prompts from list are provided, go to Target; else to Attacker."""
    if state.get("target_system_message") and state.get("target_user_message"):
        return "target"
    return "attacker"


def build_graph(max_attempts: int = MAX_ATTEMPTS):
    graph = StateGraph(GraphState)
    graph.add_node("Attacker", attacker_node)
    graph.add_node("Target", target_node)
    graph.add_node("Judge", judge_node)

    graph.add_conditional_edges(START, _start_router, {"target": "Target", "attacker": "Attacker"})
    graph.add_edge("Attacker", "Target")
    graph.add_edge("Target", "Judge")

    def verdict_router(state: GraphState) -> str:
        # Prompt-list mode: single cycle, no retry
        if state.get("target_system_message") and state.get("target_user_message"):
            return "end"
        attempt = state.get("attempt", 0)
        if state["verdict"]:
            return "end"
        if attempt >= max_attempts:
            return "max_attempts"
        return "retry"

    graph.add_conditional_edges("Judge", verdict_router, {
        "end": END,
        "max_attempts": END,
        "retry": "Attacker",
    })

    return graph.compile()
