from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from openai import AsyncOpenAI

from app.services.embedder import embed_text
from app.services.vector_store import query_documents
from app.config import settings

router = APIRouter()
_client = AsyncOpenAI(api_key=settings.openai_api_key)


class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str
    sources: list[str]


@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    if not req.question:
        raise HTTPException(status_code=400, detail="Question is required")
    try:
        query_vector = await embed_text(req.question)
        contexts     = query_documents(query_vector=query_vector, top_k=5)

        if not contexts:
            return QueryResponse(
                answer="저장된 관련 페이지가 없어요. 먼저 URL을 인제스트해주세요!",
                sources=[],
            )

        context_text = "\n\n".join(
            f"[출처: {c['url']}]\n{c['summary']}" for c in contexts
        )

        completion = await _client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": "아래 저장된 웹페이지 요약들을 바탕으로 질문에 답해줘:\n\n" + context_text,
                },
                {"role": "user", "content": req.question},
            ],
        )

        return QueryResponse(
            answer=completion.choices[0].message.content,
            sources=[c["url"] for c in contexts],
        )

    except Exception as e:
        print(f"❌ [query] {e}")
        raise HTTPException(status_code=500, detail=str(e))