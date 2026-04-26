from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str
    pinecone_api_key: str
    pinecone_index: str = "tldr-rag"
    embed_model: str = "text-embedding-3-small"
    llm_model: str = "gpt-3.5-turbo"

    class Config:
        env_file = ".env"


settings = Settings()