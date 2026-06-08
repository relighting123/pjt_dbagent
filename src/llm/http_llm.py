from __future__ import annotations

from langchain_openai import ChatOpenAI

from src.config import LLMSettings, get_settings


def create_llm(settings: LLMSettings | None = None) -> ChatOpenAI:
    """사내 HTTP LLM(OpenAI 호환 API) 클라이언트를 생성합니다."""
    settings = settings or get_settings()

    return ChatOpenAI(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        timeout=settings.llm_timeout,
    )
