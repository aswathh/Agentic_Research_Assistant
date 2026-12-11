from langchain_groq import ChatGroq
from ragas import EvaluationDataset, evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import Faithfulness, LLMContextRecall
from ragas.run_config import RunConfig

from app.config import settings
from evals.common import GOLDEN, ask

rows = []
for g in GOLDEN:
    out = ask(g["question"])
    rows.append({
        "user_input": g["question"],
        "retrieved_contexts": out["sources"],
        "response": out["answer"],
        "reference": g["reference"],
    })

judge = LangchainLLMWrapper(ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key))
result = evaluate(
    EvaluationDataset.from_list(rows),
    metrics=[Faithfulness(), LLMContextRecall()],
    llm=judge,
    run_config=RunConfig(max_workers=2),   # keeps you under Groq rate limits
)
print(result)
result.to_pandas().to_csv("evals/ragas_report.csv", index=False)