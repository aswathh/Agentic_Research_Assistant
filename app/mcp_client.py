from langchain_mcp_adapters.client import MultiServerMCPClient

from app.config import settings

_client = MultiServerMCPClient(
    {"docs": {"transport": "streamable_http", "url": settings.mcp_url}}
)

async def search_docs(query: str) -> list[str]:
    tools = await _client.get_tools()
    tool = next(t for t in tools if t.name == "search_docs")
    result = await tool.ainvoke({"query": query})
    if isinstance(result, str):
        return [result]
    return [b["text"] if isinstance(b, dict) else str(b) for b in result]