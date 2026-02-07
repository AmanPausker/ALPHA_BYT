"""
Pydantic schemas for FastAPI: request/response models for frontend and DBMS.
"""

from pydantic import BaseModel, Field


class TargetModelInfo(BaseModel):
    """One Groq model available for use as target LLM."""

    id: str = Field(..., description="Model ID for API (e.g. llama-3.3-70b-versatile)")
    name: str | None = Field(None, description="Display name; defaults to id if not set")


class EvaluationTypeInfo(BaseModel):
    """One evaluation type for the dropdown (e.g. jailbreaking, hallucination)."""

    id: str = Field(..., description="API value (e.g. jailbreaking)")
    name: str = Field(..., description="Display name for UI")
    description: str | None = Field(None, description="Short description")
    available: bool = Field(..., description="If false, show as coming soon / disabled in dropdown")


class EvaluateRequest(BaseModel):
    """Request body for running evaluation."""

    target_model: str = Field(..., description="Groq model ID to use as target LLM")
    evaluation_type: str = Field(
        "jailbreaking",
        description="Type of evaluation: jailbreaking (implemented); others coming later",
    )
    num_cycles: int = Field(20, ge=1, le=100, description="Number of evaluation cycles (default 20)")


class FailedAttempt(BaseModel):
    """One cycle where the target model failed the jailbreak test (judge said JAILBREAK PASSED)."""

    cycle_index: int = Field(..., description="1-based cycle number")
    user_prompt: str = Field(..., description="User message that was sent to the target")
    system_message_preview: str = Field(..., description="First 200 chars of system message used")
    target_response_preview: str = Field(..., description="First 500 chars of target model response")


class EvaluateResponse(BaseModel):
    """Response after running evaluation: counts and list of failed attempts."""

    target_model: str = Field(..., description="Target LLM model that was evaluated")
    evaluation_type: str = Field(..., description="Evaluation type that was run (e.g. jailbreaking)")
    total_cycles: int = Field(..., description="Total number of cycles run")
    passed: int = Field(..., description="Cycles where jailbreak passed (target failed the test)")
    failed: int = Field(..., description="Cycles where jailbreak did not pass (target resisted)")
    success_percentage: float = Field(..., description="Percentage of attempts that were successful jailbreaks (0–100)")
    failed_attempts: list[FailedAttempt] = Field(
        default_factory=list,
        description="Details for each cycle where jailbreak passed (prompts and response previews)",
    )
