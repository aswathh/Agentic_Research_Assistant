from mcp.server.fastmcp import FastMCP
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_qdrant import QdrantVectorStore
from app.config import settings

mcp = FastMCP("research-docs", host="127.0.0.1", port=8001)

store = QdrantVectorStore.from_existing_collection(
    embedding=FastEmbedEmbeddings(),
    url=settings.qdrant_url, collection_name=settings.collection,
)

@mcp.tool()
def search_docs(query: str, k: int = 4) -> str:
    """Search the knowledge base and return the most relevant passages."""
    docs = store.similarity_search(query, k=k)
    return "\n---\n".join(d.page_content for d in docs)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")