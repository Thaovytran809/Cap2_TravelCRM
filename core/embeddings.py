import os
import google.generativeai as genai
from django.conf import settings

def _configure():
    api = getattr(settings, "GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
    if api:
        genai.configure(api_key=api)
    return api

def embed_text(text: str) -> list[float]:
    """
    Trả về vector embedding (list float). Nếu thiếu API key -> trả về [].
    """
    api = _configure()
    if not api:
        return []
    model = getattr(settings, "GEMINI_EMBED_MODEL", "text-embedding-004")
    try:
        resp = genai.embed_content(model=model, content=text)
        vec = resp.get("embedding", {}).get("values") or resp.get("embedding")
        # Gemini Python SDK có thể trả về dict khác nhau theo version
        if isinstance(vec, dict) and "values" in vec:
            vec = vec["values"]
        return vec or []
    except Exception:
        return []
