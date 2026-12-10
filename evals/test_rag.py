import json
import re

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric
from deepeval.models import DeepEvalBaseLLM
from deepeval.test_case import LLMTestCase
from langchain_groq import ChatGroq

from app.config import settings
from evals.common import GOLDEN, ask


class GroqJudge(DeepEvalBaseLLM):
    def load_model(self):
        return ChatGroq(
            model="openai/gpt-oss-20b",
            api_key=settings.groq_api_key,
            max_retries=8,
        )
    @staticmethod
    def _parse(text, schema):
        match = re.search(r"\{.*\}", text, re.DOTALL)
        return schema(**json.loads(match.group(0)))

    def generate(self, prompt, schema=None):
        m = self.load_model()
        if schema:
            text = m.invoke(prompt + "\n\nRespond with valid JSON only.").content
            return self._parse(text, schema)
        return m.invoke(prompt).content

    async def a_generate(self, prompt, schema=None):
        m = self.load_model()
        if schema:
            text = (await m.ainvoke(prompt + "\n\nRespond with valid JSON only.")).content
            return self._parse(text, schema)
        return (await m.ainvoke(prompt)).content

    def get_model_name(self):
        return "groq-judge"


judge = GroqJudge()


@pytest.mark.parametrize("item", GOLDEN, ids=[g["question"][:40] for g in GOLDEN])
def test_rag(item):
    out = ask(item["question"])
    case = LLMTestCase(
        input=item["question"],
        actual_output=out["answer"],
        retrieval_context=out["sources"],
    )
    assert_test(
        case,
        [
            FaithfulnessMetric(threshold=0.7, model=judge),
            AnswerRelevancyMetric(threshold=0.7, model=judge),
        ],
    )