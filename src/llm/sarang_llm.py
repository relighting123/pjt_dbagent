from langchain_openai import ChatOpenAI

from src.config.settings import Settings


def get_sarang_llm(settings: Settings) -> ChatOpenAI:
    """사내 Sarang 모델 (OpenAI 호환 API) LLM 인스턴스."""
    return ChatOpenAI(
        model=settings.sarang_model_name,
        api_key=settings.sarang_api_key,
        base_url=settings.sarang_api_base_url,
        temperature=settings.llm_temperature,
    )
