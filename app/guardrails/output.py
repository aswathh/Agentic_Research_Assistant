from guardrails import Guard
from pydantic import BaseModel, Field

class Answer(BaseModel):
    answer: str = Field(description="Final answer grounded in the context")

_guard = Guard.for_pydantic(Answer)

def validate_answer(raw: str) -> str:
    try:
        outcome = _guard.parse(raw)
        if outcome.validation_passed and outcome.validated_output:
            return outcome.validated_output["answer"]
    except Exception:
        pass
    return "I couldn't produce a valid answer. Please rephrase your question."