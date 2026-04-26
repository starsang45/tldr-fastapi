import hashlib
from pinecone import Pinecone
from app.config import settings

_pc = Pinecone(api_key=settings.pinecone_api_key)
_index = _pc.Index(settings.pinecone_index)


def _url_to_id(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()


def upsert_document(url: str, summary: str, vector: list[float]) -> None:
    _index.upsert(vectors=[
        {
            "id": _url_to_id(url),
            "values": vector,
            "metadata": {"url": url, "summary": summary},
        }
    ])


def query_documents(query_vector: list[float], top_k: int = 5) -> list[dict]:
    results = _index.query(
        vector=query_vector,
        top_k=top_k,
        include_metadata=True,
    )
    return [
        {
            "url":     m.metadata.get("url", ""),
            "summary": m.metadata.get("summary", ""),
            "score":   m.score,
        }
        for m in results.matches
        if m.metadata
    ]