import json
import logging
import re

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from app.config import settings
from app.llm_mode import llm_provider

logger = logging.getLogger(__name__)


def get_llm(temperature: float = 0.3) -> BaseChatModel:
    provider = llm_provider()

    if provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=settings.groq_model,
            groq_api_key=settings.groq_api_key,
            temperature=temperature,
            max_retries=1,
        )

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.gemini_api_key,
            temperature=temperature,
            max_retries=0,
        )

    raise ValueError("No LLM provider configured. Set LLM_PROVIDER=groq or gemini in backend/.env")


def extract_json(text: str) -> dict | list:
    """Extract JSON from LLM response, handling markdown code blocks."""
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence_match:
        text = fence_match.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        brace_match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)
        if brace_match:
            return json.loads(brace_match.group(1))
        raise


def format_llm_error(exc: Exception) -> str:
    """Return a clear, user-facing message for LLM API failures."""
    error = str(exc)
    error_lower = error.lower()
    exc_name = type(exc).__name__
    provider = llm_provider() or "LLM"

    if (
        "429" in error
        or "quota" in error_lower
        or "resourceexhausted" in exc_name.lower()
        or "rate limit" in error_lower
        or "rate_limit" in error_lower
        or "too many requests" in error_lower
    ):
        return (
            f"{provider.title()} API rate limit reached. The pipeline will use built-in templates. "
            "Try LLM_MODE=minimal or balanced to use fewer calls, or wait a few minutes."
        )

    if (
        "API_KEY_INVALID" in error
        or "api key not valid" in error_lower
        or "invalid api key" in error_lower
        or "invalid_api_key" in error_lower
        or "permission_denied" in error_lower
        or "401" in error
        or "authentication" in error_lower
    ):
        key_name = "GROQ_API_KEY" if provider == "groq" else "GEMINI_API_KEY"
        key = settings.groq_api_key if provider == "groq" else settings.gemini_api_key
        if key and ("your_" in key.lower() or "changeme" in key.lower()):
            return (
                f"{key_name} is still the placeholder text. "
                f"Replace it with a real key in backend/.env "
                f"({'https://console.groq.com/keys' if provider == 'groq' else 'Google AI Studio'})"
            )
        return f"{provider.title()} authentication failed. Verify {key_name} in backend/.env"

    if "404" in error and "model" in error_lower:
        model = settings.groq_model if provider == "groq" else settings.gemini_model
        return f"Model '{model}' is not available. Check your provider model setting in backend/.env"

    return error[:300] if error else f"{provider} API error: {exc_name}"


async def invoke_llm(system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
    if llm_provider() == "off":
        raise ValueError("LLM is disabled (LLM_MODE=off). Using templates instead.")

    llm = get_llm(temperature)
    messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
    try:
        response = await llm.ainvoke(messages)
        content = response.content
        if isinstance(content, list):
            content = "".join(str(part) for part in content)
        return content
    except Exception as e:
        message = format_llm_error(e)
        logger.warning("LLM call failed (%s): %s", llm_provider(), message)
        raise RuntimeError(message) from e
