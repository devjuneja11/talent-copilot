from abc import ABC, abstractmethod

from openai import AsyncOpenAI

from app.config import get_settings

settings = get_settings()


class EmbeddingProvider(ABC):
    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class OpenRouterEmbeddingProvider(EmbeddingProvider):
    def __init__(self) -> None:
        self.client = AsyncOpenAI(
            api_key=settings.openrouter_api_key,
            base_url=settings.openrouter_base_url,
        )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        resp = await self.client.embeddings.create(
            model=settings.openrouter_embedding_model, input=texts
        )
        return [d.embedding for d in resp.data]


class LocalEmbeddingProvider(EmbeddingProvider):
    async def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("Local embeddings are not configured; use OpenRouter.")


def get_embedder() -> EmbeddingProvider:
    if settings.llm_provider == "ollama":
        return LocalEmbeddingProvider()
    if settings.llm_provider == "openrouter":
        return OpenRouterEmbeddingProvider()
    raise ValueError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")
