from openai import AsyncOpenAI
from app.config import settings

_client = AsyncOpenAI(api_key=settings.openai_api_key)


async def summarize_text(text: str) -> str:
    completion = await _client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that summarizes web pages in under 300 characters.",
            },
            {
                "role": "user",
                "content": f"Summarize this page in under 300 characters:\n\n{text}",
            },
        ],
    )
    return completion.choices[0].message.content