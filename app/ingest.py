from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient

from app.config import settings
from app.privacy import redact


def main():
    docs = DirectoryLoader("data", glob="**/*.*", loader_cls=TextLoader).load()
    chunks = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100).split_documents(docs)
    for c in chunks:
        c.page_content = redact(c.page_content)
    QdrantClient(url=settings.qdrant_url).delete_collection(settings.collection) 
    QdrantVectorStore.from_documents(
        chunks, FastEmbedEmbeddings(),
        url=settings.qdrant_url, collection_name=settings.collection,
    )
    print(f"Indexed {len(chunks)} chunks")

if __name__ == "__main__":
    main()