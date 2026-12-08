from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from pydantic import BaseModel
from langfuse.langchain import CallbackHandler
from app.graph import graph

app = FastAPI(title="Agentic Research Assistant")

class Ask(BaseModel):
    question: str

@app.post("/ask")
def ask(body: Ask):
    result = graph.invoke(
        {"question": body.question},
        config={"callbacks": [CallbackHandler()]},
    )
    return {"answer": result["answer"], "sources": result["context"]}