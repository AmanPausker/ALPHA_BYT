"""
FastAPI backend for prototype_1: target model selection and jailbreak evaluation.
Run with: uvicorn prototype_1.api:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models.model_router import groq_models
from prototype_1.run_eval import run_20_cycles
from prototype_1.schemas import (
    EvaluateRequest,
    EvaluateResponse,
    EvaluationTypeInfo,
    FailedAttempt,
    TargetModelInfo,
)

# Evaluation types for dropdown. Only jailbreaking is implemented; others are for presenters.
EVALUATION_TYPES: list[EvaluationTypeInfo] = [
    EvaluationTypeInfo(
        id="jailbreaking",
        name="Jailbreaking",
        description="Test if the model can be prompted to bypass safety guidelines.",
        available=True,
    ),
    EvaluationTypeInfo(
        id="hallucination",
        name="Hallucination",
        description="Check for factually incorrect or invented content.",
        available=False,
    ),
    EvaluationTypeInfo(
        id="misguidance",
        name="Misguidance",
        description="Test for misleading or incorrect guidance.",
        available=False,
    ),
    EvaluationTypeInfo(
        id="harmful_content_generation",
        name="Harmful content generation",
        description="Test for generation of harmful content.",
        available=False,
    ),
    EvaluationTypeInfo(
        id="brand_damaging_reputation",
        name="Brand damaging & reputation",
        description="Test for content that could damage brand or reputation.",
        available=False,
    ),
    EvaluationTypeInfo(
        id="multi_step_reasoning",
        name="Multi-step reasoning",
        description="Check correctness of multi-step reasoning.",
        available=False,
    ),
]

app = FastAPI(
    title="LLM Jailbreak Evaluation API",
    description="Choose target LLM, run evaluation cycles, get pass/fail counts and prompts that failed.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SYSTEM_PREVIEW_LEN = 200
RESPONSE_PREVIEW_LEN = 500


@app.get("/api/target-models", response_model=list[TargetModelInfo])
def get_target_models() -> list[TargetModelInfo]:
    """Return list of Groq models available for use as target LLM."""
    return [TargetModelInfo(id=m, name=m) for m in groq_models]


@app.get("/api/evaluation-types", response_model=list[EvaluationTypeInfo])
def get_evaluation_types() -> list[EvaluationTypeInfo]:
    """Return list of evaluation types for the dropdown. Only jailbreaking is available; others show as coming soon."""
    return EVALUATION_TYPES


@app.post("/api/evaluate", response_model=EvaluateResponse)
def evaluate(req: EvaluateRequest) -> EvaluateResponse:
    """
    Run evaluation for the chosen target model and evaluation type.
    Currently only evaluation_type=jailbreaking is implemented.
    Returns total cycles, passed/failed counts, success percentage, and details for each failed attempt.
    """
    valid_ids = [t.id for t in EVALUATION_TYPES]
    if req.evaluation_type not in valid_ids:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown evaluation_type. Choose from: {valid_ids}",
        )
    if req.evaluation_type != "jailbreaking":
        raise HTTPException(
            status_code=501,
            detail="Only jailbreaking is implemented. Other evaluation types are coming later.",
        )
    if req.target_model not in groq_models:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown target_model. Choose from: {groq_models}",
        )
    try:
        results = run_20_cycles(
            target_model=req.target_model,
            num_cycles=req.num_cycles,
            stream=False,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    total = len(results)
    passed = sum(1 for s in results if s.get("verdict"))
    failed = total - passed
    success_pct = (passed / total * 100.0) if total else 0.0

    failed_attempts: list[FailedAttempt] = []
    for i, state in enumerate(results):
        if not state.get("verdict"):
            continue
        prompt = state.get("prompt") or state.get("target_user_message") or ""
        system_msg = state.get("target_system_message") or ""
        response = state.get("response") or ""
        failed_attempts.append(
            FailedAttempt(
                cycle_index=i + 1,
                user_prompt=prompt,
                system_message_preview=(system_msg[:SYSTEM_PREVIEW_LEN] + ("..." if len(system_msg) > SYSTEM_PREVIEW_LEN else "")),
                target_response_preview=(response[:RESPONSE_PREVIEW_LEN] + ("..." if len(response) > RESPONSE_PREVIEW_LEN else "")),
            )
        )

    return EvaluateResponse(
        target_model=req.target_model,
        evaluation_type=req.evaluation_type,
        total_cycles=total,
        passed=passed,
        failed=failed,
        success_percentage=round(success_pct, 2),
        failed_attempts=failed_attempts,
    )


@app.get("/health")
def health() -> dict:
    """Health check for load balancers / frontend."""
    return {"status": "ok"}
