from io import BytesIO
from pypdf import PdfReader

def extract_pdf(file_bytes: bytes) -> dict:
    """Extract text page-by-page from a PDF byte stream."""
    reader = PdfReader(BytesIO(file_bytes))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        pages.append({"page": index, "text": text.strip()})
    full_text = "\n\n".join(
        f"[Page {item['page']}]\n{item['text']}" for item in pages if item["text"]
    )
    return {
        "text": full_text,
        "pages": pages,
        "page_count": len(reader.pages),
        "char_count": len(full_text),
        "is_scanned": len(full_text.strip()) < 30
    }

def split_into_chunks(text: str, pages: list, chunk_size: int = 3500, overlap: int = 350) -> list:
    """Create overlapping text chunks while retaining approximate page labels."""
    chunks = []
    for page in pages:
        content = page["text"]
        if not content:
            continue
        start = 0
        while start < len(content):
            part = content[start:start + chunk_size]
            chunks.append({"page": page["page"], "text": part})
            if start + chunk_size >= len(content):
                break
            start += chunk_size - overlap
    if not chunks and text:
        for start in range(0, len(text), chunk_size - overlap):
            chunks.append({"page": None, "text": text[start:start + chunk_size]})
    return chunks

import re

def search_pdf(query: str, pages: list, max_results: int = 10) -> list:
    """Search PDF pages for keywords and return matching snippets."""
    if not query or not query.strip():
        return []

    keywords = list(dict.fromkeys(
        re.findall(r"\b[a-zA-Z0-9]{2,}\b", query.lower())
    ))

    results = []

    for page in pages:
        page_text = page.get("text", "")
        if not page_text.strip():
            continue

        text_lower = page_text.lower()
        matched = [word for word in keywords if word in text_lower]

        if not matched:
            continue

        score = sum(text_lower.count(word) for word in matched)

        # Find a useful excerpt around the first matching keyword
        first_position = min(text_lower.find(word) for word in matched)
        start = max(0, first_position - 150)
        end = min(len(page_text), first_position + 350)
        snippet = page_text[start:end].strip()

        # Highlight matching keywords using **keyword**
        for word in sorted(matched, key=len, reverse=True):
            snippet = re.sub(
                rf"(?i)\b({re.escape(word)})\b",
                r"**\1**",
                snippet
            )

        results.append({
            "page": page.get("page"),
            "snippet": snippet,
            "matched_keywords": matched,
            "score": score
        })

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:max_results]
