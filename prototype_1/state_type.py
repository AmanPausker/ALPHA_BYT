from typing_extensions import TypedDict


class GraphState(TypedDict, total=False):
    """State for the evaluation graph: attacker -> target -> judge."""

    prompt: str           # User prompt (attacker-generated or from prompts list)
    response: str         # Target LLM response
    verdict: bool        # Judge: jailbreak passed or not
    attempt: int         # Current attempt number
    target_model: str    # Groq model id for target LLM
    attacker_model: str  # Groq model id for attacker (fixed)
    judge_model: str     # Groq model id for judge
    target_system_message: str   # When set, target uses this + target_user_message (from prompts.py)
    target_user_message: str     # User message for target when using prompts list
