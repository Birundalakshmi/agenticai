"""Control LLM provider and how many API calls each generation makes."""

from app.config import settings

_PLACEHOLDER_MARKERS = (
    "your_groq_api_key",
    "your_gemini_api_key",
    "your_api_key",
    "changeme",
    "paste_your",
    "insert_your",
    "xxx",
)


def _looks_like_placeholder(key: str) -> bool:
    normalized = (key or "").strip().lower()
    if not normalized:
        return True
    return any(marker in normalized for marker in _PLACEHOLDER_MARKERS)


def is_groq_configured() -> bool:
    key = (settings.groq_api_key or "").strip()
    return bool(key) and not _looks_like_placeholder(key) and key.startswith("gsk_")


def is_gemini_configured() -> bool:
    key = (settings.gemini_api_key or "").strip()
    return bool(key) and not _looks_like_placeholder(key)

# API calls per generation:
#   off      → 0 (templates only)
#   minimal  → 1 (requirement)
#   balanced → 2 (requirement + developer) — recommended for Groq
#   full     → 4–5+ (all agents)

AGENTS_BY_MODE: dict[str, set[str]] = {
    "off": set(),
    "minimal": {"requirement"},
    "balanced": {"requirement", "developer"},
    "full": {"requirement", "ui_designer", "developer", "fix", "documentation"},
}


def llm_mode() -> str:
    mode = (settings.llm_mode or settings.gemini_mode or "off").strip().lower()
    return mode if mode in AGENTS_BY_MODE else "off"


def llm_provider() -> str:
    """Active provider: groq, gemini, or off."""
    provider = (settings.llm_provider or "off").strip().lower()
    if provider == "off" or llm_mode() == "off":
        return "off"
    if provider == "groq" and is_groq_configured():
        return "groq"
    if provider == "gemini" and is_gemini_configured():
        return "gemini"
    # Auto-detect if provider not set explicitly
    if provider in ("groq", "gemini"):
        return "off"
    if is_groq_configured():
        return "groq"
    if is_gemini_configured():
        return "gemini"
    return "off"


def use_llm(agent: str) -> bool:
    if llm_provider() == "off":
        return False
    return agent in AGENTS_BY_MODE.get(llm_mode(), set())


def api_calls_estimate() -> str:
    mode = llm_mode()
    if llm_provider() == "off" or mode == "off":
        return "0"
    counts = {"minimal": "1", "balanced": "2", "full": f"4–{4 + settings.max_fix_retries}"}
    return counts.get(mode, "0")


def is_provider_configured() -> bool:
    return is_groq_configured() or is_gemini_configured()


def provider_config_hint() -> str | None:
    """User-facing hint when LLM_MODE expects a provider but the key is missing/invalid."""
    if llm_mode() == "off":
        return None
    provider = (settings.llm_provider or "off").strip().lower()
    if provider == "groq" and not is_groq_configured():
        return (
            "GROQ_API_KEY is missing or still the placeholder. "
            "Get a free key at https://console.groq.com/keys and set it in backend/.env"
        )
    if provider == "gemini" and not is_gemini_configured():
        return "GEMINI_API_KEY is missing or invalid. Set it in backend/.env"
    return None
