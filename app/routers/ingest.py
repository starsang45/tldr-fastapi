from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.scraper import scrape_url
from app.services.summarizer import summarize_text
from app.services.embedder import embed_text
from app.services.vector_store import upsert_document

router = APIRouter()


class IngestRequest(BaseModel):
    url: str

class IngestResponse(BaseModel):
    url: str
    summary: str


@router.post("/ingest", response_model=IngestResponse)
async def ingest(req: IngestRequest):
    if not req.url:
        raise HTTPException(status_code=400, detail="URL is required")
    try:
        raw_text = await scrape_url(req.url)
        summary  = await summarize_text(raw_text)
        vector   = await embed_text(summary)
        upsert_document(url=req.url, summary=summary, vector=vector)
        return IngestResponse(url=req.url, summary=summary)
    except Exception as e:
        print(f"❌ [ingest] {e}")
        raise HTTPException(status_code=500, detail=str(e))