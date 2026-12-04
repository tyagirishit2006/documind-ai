import re
from collections import Counter
from modules.ai_engine import _gemini
from config import MAX_CONTEXT_CHARS

def compare_documents(text_a: str, text_b: str) -> str:
    if not text_a.strip() or not text_b.strip():
        return "One or both PDFs contain no selectable text. OCR scanned documents before comparing."
    prompt = f"""Compare the two supplied documents. Identify shared themes, substantive differences, unique points in each, and any important caveats. Do not invent facts. Use a clear table where useful.\n\nDOCUMENT A:\n{text_a[:MAX_CONTEXT_CHARS//2]}\n\nDOCUMENT B:\n{text_b[:MAX_CONTEXT_CHARS//2]}"""
    result = _gemini(prompt)
    if result:
        return result
    def keywords(text):
        stop = set("this that with from have were your their about which when what where into also than then they them been being will would could should".split())
        return Counter(w for w in re.findall(r"\b[a-zA-Z]{4,}\b", text.lower()) if w not in stop)
    a, b = keywords(text_a), keywords(text_b)
    common = [w for w,_ in (a & b).most_common(15)]
    only_a = [w for w,_ in (a-b).most_common(15)]
    only_b = [w for w,_ in (b-a).most_common(15)]
    return ("**Local comparison (Gemini not configured)**\n\n"
            "This comparison uses recurring vocabulary as a quick indicator, not semantic interpretation.\n\n"
            f"**Shared recurring terms:** {', '.join(common) or 'None detected'}\n\n"
            f"**More prominent in Document A:** {', '.join(only_a) or 'None detected'}\n\n"
            f"**More prominent in Document B:** {', '.join(only_b) or 'None detected'}\n\n"
            "Add a Gemini API key for a meaning-based comparison of claims, sections, and differences.")
