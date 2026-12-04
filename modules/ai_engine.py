import re
from collections import Counter
from config import GEMINI_API_KEY, GEMINI_MODEL, MAX_CONTEXT_CHARS

def _gemini(prompt: str):
    if not GEMINI_API_KEY:
        return None
    try:
        from google import genai
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return response.text
    except Exception as exc:
        return f"Gemini request failed: {exc}"

def _sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if len(s.strip()) > 35]

def _extractive_summary(text, limit=8):
    sentences = _sentences(text)
    if not sentences:
        return "No selectable text was found. This may be a scanned PDF; run OCR on the file and upload the searchable version."
    words = re.findall(r"\b[a-zA-Z]{4,}\b", text.lower())
    stop = set("this that with from have were your their about which when what where into also than then they them been being will would could should document pages page".split())
    freq = Counter(w for w in words if w not in stop)
    scored = []
    for i, sentence in enumerate(sentences):
        terms = re.findall(r"\b[a-zA-Z]{4,}\b", sentence.lower())
        score = sum(freq[t] for t in terms) / max(len(terms), 1)
        scored.append((score, i, sentence))
    chosen = sorted(sorted(scored, reverse=True)[:limit], key=lambda x:x[1])
    return "\n".join(f"- {s}" for _,_,s in chosen)

def summarize_text(text: str, length="Standard") -> str:
    if not text.strip():
        return "No selectable text was found in this PDF. It may contain scanned images rather than embedded text."
    size = {"Brief": "a concise summary in 5 bullet points", "Standard": "a structured summary with overview, key points, and conclusion", "Detailed": "a detailed section-wise summary with important facts and conclusions"}.get(length, "a structured summary")
    prompt = f"""You are a careful document analyst. Summarize only the supplied document. Do not invent facts. If the text is incomplete, say so. Produce {size}.\n\nDOCUMENT:\n{text[:MAX_CONTEXT_CHARS]}"""
    result = _gemini(prompt)
    return result or ("**Local extractive summary (Gemini not configured)**\n\n" + _extractive_summary(text, 5 if length=="Brief" else 10))


def answer_question(question: str, chunks: list, history=None) -> str:
    """Retrieve and display the most relevant PDF passages locally."""

    import re

    stop_words = {
        "the", "is", "are", "was", "were", "what", "which",
        "who", "when", "where", "why", "how", "does", "do",
        "did", "can", "could", "would", "should", "and", "or",
        "of", "in", "on", "at", "to", "for", "from", "with",
        "about", "explain", "describe", "tell", "me", "give",
        "list", "show", "this", "that", "these", "those"
    }

    question_words = set(
        re.findall(r"\b[a-zA-Z]{3,}\b", question.lower())
    )
    terms = question_words - stop_words

    if not terms:
        return "Please enter a more specific question about your PDF."

    ranked = []

    for chunk in chunks:
        chunk_text = chunk.get("text", "")
        page = chunk.get("page", "?")

        words = set(
            re.findall(r"\b[a-zA-Z]{3,}\b", chunk_text.lower())
        )

        matches = terms & words
        score = len(matches)

        if question.lower().strip() in chunk_text.lower():
            score += 5

        if score > 0:
            ranked.append((score, page, chunk_text, matches))

    ranked.sort(key=lambda item: item[0], reverse=True)

    if not ranked:
        return (
            "I couldn't find relevant passages for this question "
            "in the selected PDF. Try using different keywords."
        )

    # Keep the best five passages and avoid duplicate excerpts.
    selected = []
    seen = set()

    for score, page, text, matches in ranked:
        excerpt = " ".join(text.split())

        if excerpt not in seen:
            selected.append((score, page, excerpt, matches))
            seen.add(excerpt)

        if len(selected) == 5:
            break

    result = [
        "### Document Search Results",
        f"Found **{len(selected)} relevant passage(s)** for your question.",
        "",
        "These results are retrieved directly from your uploaded PDF. "
        "They are not AI-generated answers.",
        "",
        "### Relevant passages"
    ]

    for index, (score, page, excerpt, matches) in enumerate(selected, 1):
        result.extend([
            f"**{index}. Source: Page {page}**",
            f"Matched keywords: {', '.join(sorted(matches))}",
            "",
            excerpt[:1000] + ("..." if len(excerpt) > 1000 else ""),
            ""
        ])

    result.extend([
        "---",
        "**Source:** Currently selected PDF",
        "**Method:** Local keyword-based retrieval",
        "**AI API:** Not required"
    ])

    return "\n".join(result)


def extract_key_information(text: str) -> str:
    if not text.strip():
        return "No selectable text was found. Scanned PDFs require OCR before information can be extracted."
    prompt = f"""Extract key information from this document. Use headings for people/organizations, dates, amounts/numbers, key terms, and decisions/actions. Only report items explicitly present. If a category has no evidence, say 'Not identified'.\n\nDOCUMENT:\n{text[:MAX_CONTEXT_CHARS]}"""
    result = _gemini(prompt)
    if result:
        return result
    dates = sorted(set(re.findall(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b", text, re.I)))
    numbers = sorted(set(re.findall(r"(?:₹|Rs\.?|INR|\$|USD|€)?\s?\b\d[\d,]*(?:\.\d+)?%?\b", text)))[:30]
    return ("**Local extraction (Gemini not configured)**\n\n"
            "**Dates identified**\n" + ("\n".join(f"- {x}" for x in dates[:25]) or "- Not identified") +
            "\n\n**Numbers and figures identified**\n" + ("\n".join(f"- {x}" for x in numbers) or "- Not identified") +
            "\n\n**Note:** Add a Gemini API key for semantic extraction of names, decisions, and key terms.")

