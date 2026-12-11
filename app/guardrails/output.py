import logging

from guardrails import Guard
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class Answer(BaseModel):
    answer: str = Field(description="Final answer grounded in the context")

_guard = Guard.for_pydantic(Answer)

def validate_answer(raw: str) -> str:
    try:
        outcome = _guard.parse(raw)
        if outcome.validation_passed and outcome.validated_output:
            return outcome.validated_output["answer"]
    except (ValueError, TypeError, KeyError) as e:
       logger.warning("Guardrails validation failed: %s", e)
       return "I couldn't produce a valid answer. Please try rephrasing your question."