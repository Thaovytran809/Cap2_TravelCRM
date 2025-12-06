# chatbot/utils_rag.py
import os
import math
import numpy as np
import google.generativeai as genai
from typing import List, Tuple, Dict, Any

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "models/embedding-001")
CHAT_MODEL  = os.getenv("GEMINI_CHAT_MODEL", "gemini-2.0-flash")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def _to_np(v) -> np.ndarray:
    if v is None:
        return None
    try:
        return np.asarray(v, dtype=np.float32)
    except Exception:
        return None

def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    if a is None or b is None:
        return 0.0
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))

def embed_text_en(text_en: str) -> np.ndarray:
    """
    Tạo embedding cho câu hỏi TIẾNG ANH bằng Gemini Embeddings.
    """
    if not GEMINI_API_KEY:
        raise RuntimeError("Thiếu GEMINI_API_KEY")
    resp = genai.embed_content(model=EMBED_MODEL, content=text_en)
    vec = resp.get("embedding") or resp.get("data", [{}])[0].get("embedding")
    return _to_np(vec)

def translate_vi_to_en(text_vi: str) -> str:
    """
    Dịch nhanh VI -> EN bằng chính Gemini (hoặc bạn có thể thay bằng API dịch khác).
    """
    if not GEMINI_API_KEY:
        # fallback: trả nguyên văn (kém chính xác khi cosine với EN)
        return text_vi
    prompt = (
        "Translate the following Vietnamese user query to natural English. "
        "Keep it concise and faithful to the meaning.\n\n"
        f"VIETNAMESE: {text_vi}\nENGLISH:"
    )
    model = genai.GenerativeModel(CHAT_MODEL)
    out = model.generate_content(prompt)
    text = (out.text or "").strip()
    return text if text else text_vi

def llm_answer_vi(user_msg_vi: str, retrieved_context: List[Dict[str, Any]]) -> str:
    """
    Gọi LLM Gemini để tổng hợp trả lời bằng TIẾNG VIỆT dựa trên ngữ cảnh retrieved (top-K).
    """
    if not GEMINI_API_KEY:
        # fallback đơn giản
        lines = ["(Chế độ fallback) Gợi ý từ cơ sở dữ liệu:"]
        for r in retrieved_context:
            d = r["destination"]
            score = r["score"]
            lines.append(f"- {d.city_name}, {d.country} (độ phù hợp ~ {score:.2f})")
        return "\n".join(lines)

    # Tạo context tóm tắt ngắn gọn (đủ cho LLM)
    ctx_lines = []
    for idx, r in enumerate(retrieved_context, 1):
        d = r["destination"]
        hotels = r.get("hotels", [])
        ctx_lines.append(
            f"[{idx}] {d.city_name}, {d.country} | region={d.region or '-'} | season={d.best_season or '-'} | "
            f"budget={d.budget_level or '-'} | language={d.language or '-'} | safety={d.safety or '-'}\n"
            f"desc: { (d.description or '')[:350] }"
        )
        if hotels:
            top_h = ", ".join([f"{h.hotel_name}({(h.average_score or 0):.1f})" for h in hotels])
            ctx_lines.append(f"hotels: {top_h}")

    system_instruction = (
        "Bạn là trợ lý du lịch nói tiếng Việt. Trình bày rõ ràng, súc tích, có cấu trúc (tiêu đề, gạch đầu dòng). "
        "Dựa trên ngữ cảnh cung cấp để trả lời; không bịa. Thêm lý do ngắn gọn vì sao phù hợp. "
        "Kết thúc bằng mục 'Gợi ý tiếp theo' để hỏi người dùng muốn xem khách sạn/chi phí/lịch trình."
    )
    user_prompt = (
        f"Ngữ cảnh điểm đến (RAG):\n" + "\n".join(ctx_lines) +
        "\n\nNgười dùng hỏi (VI):\n" + user_msg_vi +
        "\n\nHãy trả lời bằng TIẾNG VIỆT, có đánh số gợi ý, nêu lý do & mẹo ngắn. Không vượt quá ~250 từ."
    )

    model = genai.GenerativeModel(CHAT_MODEL, system_instruction=system_instruction)
    out = model.generate_content(user_prompt)
    return (out.text or "").strip()
