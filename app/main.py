from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langfuse.langchain import CallbackHandler
from app.graph import graph
from app.privacy import redact
from app.guardrails.nemo_rails import input_allowed

app = FastAPI(title="Agentic Research Assistant")

class Ask(BaseModel):
    question: str

@app.post("/ask")
async def ask(body: Ask):
    question = redact(body.question)
    if not await input_allowed(question):
        return {"answer": "Blocked by input guardrail", "sources": []}
    result = await graph.ainvoke(
        {"question": question},
        config={"callbacks": [CallbackHandler()]},
    )
    return {"answer": result["answer"], "sources": result["context"]}

@app.get("/health")
def health():
    return {"status": "ok"}