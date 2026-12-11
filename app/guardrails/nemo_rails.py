from nemoguardrails import LLMRails, RailsConfig
from nemoguardrails.rails.llm.options import RailStatus

from app.graph import llm

_rails = LLMRails(RailsConfig.from_path("app/guardrails/nemo"), llm=llm)

async def input_allowed(text: str) -> bool:
    result = await _rails.check_async([{"role": "user", "content": text}])
    return result.status != RailStatus.BLOCKED