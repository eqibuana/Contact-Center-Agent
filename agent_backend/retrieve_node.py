import requests
import os
import re
from langchain_groq import ChatGroq

VECTOR_API_URL = os.getenv("VECTOR_API_URL", "http://vector-api:8000")

# ── Language detection ────────────────────────────────────────────────────────
INDONESIAN_KEYWORDS = {
    "dan", "yang", "di", "ini", "itu", "dengan", "untuk", "tidak", "ada",
    "pada", "dari", "ke", "adalah", "dalam", "akan", "juga", "bisa", "atau",
    "saya", "kami", "anda", "mereka", "sudah", "belum", "karena", "jika",
    "bahwa", "oleh", "seperti", "setelah", "sebelum", "antara", "tersebut"
}
# def detect_language(text: str) -> str:
#     words = set(re.findall(r'\b\w+\b', text.lower()))
#     return "id" if len(words & INDONESIAN_KEYWORDS) >= 3 else "en"

# ── LLM for query expansion ───────────────────────────────────────────────────
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
)


def expand_query_with_llm(question: str) -> str:
    """
    Use LLM to dynamically generate synonyms and related terms in both
    Indonesian and English so FAISS can match unstandardized document names
    like 'PROMO RAMADHAN 2025 ELEKTRONIK_High Level 5'.
    """
    prompt = f"""You are a search query expansion assistant for a banking contact center in Indonesia.

Your task is to expand the user's search query with synonyms and related terms
in BOTH Indonesian and English so it can match documents with unstandardized names.

Examples of unstandardized document names you might need to match:
- "PROMO RAMADHAN 2025 ELEKTRONIK_High Level 5"
- "Tabungan_PermataMe_TnC_v3_FINAL"
- "KPR Syariah - Ketentuan Umum 2024"

User question: "{question}"

Instructions:
1. Extract the KEY CONCEPTS from the question.
2. For each concept, generate 5-8 synonyms/related terms in both Indonesian and English.
3. Include common abbreviations, informal terms, and formal banking terms.
4. Include year variants if relevant (e.g., 2024, 2025).
5. Output ONLY the expanded terms as a single line of space-separated words.
6. Do NOT include the original question again.
7. Do NOT add any explanation, numbering, or punctuation.

Output format (space-separated words only):
term1 term2 term3 term4 term5 ..."""

    try:
        response       = llm.invoke(prompt)
        expanded_terms = response.content.strip()

        # Clean up — remove punctuation or newlines the LLM might add
        expanded_terms = expanded_terms.replace("\n", " ").replace(",", " ").replace(".", " ")
        expanded_terms = " ".join(expanded_terms.split())

        return f"{question} {expanded_terms}"

    except Exception:
        # Fallback to original question if expansion fails
        return question


def retrieve_node(state):
    """
    1. Detect language from user question.
    2. Expand the user question with LLM-generated synonyms.
    3. Search FAISS via api.py with expanded query + smart mode (all).
    4. Return context chunks and sources dict for citation tooltips.
    """

    question = state["question"]

    # ── Detect language first (before expansion) ──
    # language = detect_language(question)
    language = state.get("language", "en")

    # ── Expand query with LLM synonyms before searching FAISS ──
    expanded_query = expand_query_with_llm(question)

    # try:
    #     res = requests.get(
    #         f"{VECTOR_API_URL}/search",
    #         params={"query": expanded_query, "mode": "all"},  # smart multi-chunk search
    #         # timeout=10,
    #         timeout=30,
    #     )
    #     res.raise_for_status()
    #     data = res.json()
    #     results = data.get("results", [])

    # except Exception as e:
    #     print(f"[retrieve_node] API error: {e}")
    #     return {**state, "context": [], "sources": {}, "language": language}
    try:
        res = requests.get(
            f"{VECTOR_API_URL}/search",
            params={"query": expanded_query, "mode": "all"},
            timeout=30,
        )
        res.raise_for_status()

        data = res.json()

        # ✅ HANDLE BOTH RESPONSE FORMATS
        if isinstance(data, list):
            results = data
        elif isinstance(data, dict):
            results = data.get("results") or data.get("documents") or []
        else:
            results = []

        print("\n===== RAW VECTOR RESPONSE TYPE =====")
        print(type(data))
        print(data)
        print("RESULT COUNT:", len(results))
        print(results)

    except Exception as e:
        print(f"[retrieve_node] API error: {e}")
        return {**state, "context": [], "sources": {}, "language": language}

    context = []
    sources = {}

    for i, r in enumerate(results, start=1):

        # ✅ SAFE GUARD (skip invalid items)
        if not isinstance(r, dict):
            continue

        content  = r.get("content") or r.get("text") or ""
        metadata = r.get("metadata", {}) or {}

        filename = metadata.get("source") or metadata.get("filename") or "unknown"

        if content:
            context.append(content)

            snippet = content.strip()[:150].replace('"', "'")
            sources[str(i)] = {
                "snippet": snippet,
                "filename": filename,
            }
    print("\n==============================")
    print("📦 FINAL CONTEXT SENT TO LLM")
    print("==============================")

    for i, c in enumerate(context, 1):
        print(f"\n[{i}]")
        print(c[:500])  # limit to avoid huge logs

    print("\n==============================")
    print("📚 SOURCES")
    print("==============================")

    for k, v in sources.items():
        print(f"\n[{k}] File: {v['filename']}")
        print(f"Snippet: {v['snippet']}")

    # ✅ IMPORTANT: RETURN STATE
    return {
        **state,
        "context": context,
        "sources": sources,
    }