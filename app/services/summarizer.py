from openai import AsyncOpenAI
from app.config import settings

_client = AsyncOpenAI(api_key=settings.openai_api_key)


async def summarize_text(text: str) -> str:
    completion = await _client.chat.completions.create(
        model=settings.llm_model,
        max_tokens=800,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that summarizes web pages. Preserve ALL specific facts, numbers, dates, player names, stadium names, and statistics."
            },
            {
                "role": "user",
                "content": f"Summarize this page in detail (500-800 words), preserving all important facts, names, dates, and statistics:\n\n{text}"
            },
        ],
    )
    return completion.choices[0].message.content