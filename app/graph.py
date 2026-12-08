from typing import TypedDict
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_groq import ChatGroq
from langchain_qdrant import QdrantVectorStore
from langgraph.graph import StateGraph, START, END
from app.config import settings

class State(TypedDict):
    question: str
    context: list[str]
    answer: str

store = QdrantVectorStore.from_existing_collection(
    embedding=FastEmbedEmbeddings(),
    url=settings.qdrant_url, collection_name=settings.collection,
)
llm = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key)

def retrieve(state: State):
    docs = store.similarity_search(state["question"], k=4)
    return {"context": [d.page_content for d in docs]}

def write(state: State):
    ctx = "\n\n".join(state["context"])
    msg = f"Answer using only this context.\n\nContext:\n{ctx}\n\nQuestion: {state['question']}"
    return {"answer": llm.invoke(msg).content}

g = StateGraph(State)
g.add_node("retrieve", retrieve)
g.add_node("write", write)
g.add_edge(START, "retrieve")
g.add_edge("retrieve", "write")
g.add_edge("write", END)
graph = g.compile()