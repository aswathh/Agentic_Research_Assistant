from typing import TypedDict

from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph

from app.config import settings
from app.guardrails.output import validate_answer
from app.mcp_client import search_docs


class State(TypedDict):
    question: str
    context: list[str]
    answer: str

llm = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key)

async def retrieve(state: State):
    return {"context": await search_docs(state["question"])}

async def write(state: State):
    ctx = "\n\n".join(state["context"])
    prompt = (
        "Answer using only this context. Respond with JSON only,Be concise and do not repeat the question"
        'in the form {"answer": "..."}.\n\n'
        f"Context:\n{ctx}\n\nQuestion: {state['question']}"
    )
    raw = (await llm.ainvoke(prompt)).content
    return {"answer": validate_answer(raw)}

g = StateGraph(State)
g.add_node("retrieve", retrieve)
g.add_node("write", write)
g.add_edge(START, "retrieve")
g.add_edge("retrieve", "write")
g.add_edge("write", END)
graph = g.compile()