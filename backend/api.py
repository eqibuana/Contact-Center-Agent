from fastapi import FastAPI
from fastapi.responses import FileResponse
import os
from langchain_community.vectorstores import FAISS
import re
from langchain_huggingface import HuggingFaceEmbeddings

app = FastAPI()

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    # model_name="sentence-transformers/all-MiniLM-L6-v2"
)

DB_PATH = "/app/knowledge_store/vector_db/faiss_index"

db = FAISS.load_local(
    DB_PATH,
    embeddings,
    allow_dangerous_deserialization=True
)

@app.get("/")
def home():
    return {"status": "Vector DB API running"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/search")
def search(query: str):

    results = db.similarity_search(query, k=5)

    return [
        {
            "content": r.page_content,
            "metadata": r.metadata
        }
        for r in results
    ]



# @app.get("/search")
# def search(query: str, mode: str = "auto"):
#     """
#     mode:
#     - auto      → detects intent from query keywords (default)
#     - holistic  → whole file context, good for summaries
#     - per_page  → page-level context, good for specific pages
#     - semantic  → detailed chunks, good for specific facts
#     - all       → merge results from all chunk types
#     """

#     # ── Auto: detect chunk_type from query intent ──
#     if mode == "auto":
#         q = query.lower()
#         if any(w in q for w in ["summary", "summarize", "overview", "overall", "tentang", "ringkasan", "gambaran"]):
#             mode = "holistic"
#         elif any(w in q for w in ["page", "halaman", "section", "bagian", "chapter", "bab"]):
#             mode = "per_page"
#         else:
#             mode = "semantic"

#     def detect_language(text: str) -> str:
#         INDONESIAN_KEYWORDS = {
#             "dan", "yang", "di", "ini", "itu", "dengan", "untuk", "tidak", "ada",
#             "pada", "dari", "ke", "adalah", "dalam", "akan", "juga", "bisa", "atau",
#             "saya", "kami", "anda", "mereka", "sudah", "belum", "karena", "jika",
#             "bahwa", "oleh", "seperti", "setelah", "sebelum", "antara", "tersebut"
#         }
#         words = set(re.findall(r'\b\w+\b', text.lower()))
#         indonesian_hits = len(words & INDONESIAN_KEYWORDS)
#         return "id" if indonesian_hits >= 3 else "en"

#     # ── Detect query language ──
#     query_lang = detect_language(query)

#     # ── Search ──
#     if mode == "all":
#         results = []
#         seen = set()
#         for chunk_type in ["holistic", "per_page", "semantic"]:
#             hits = db.similarity_search(query, k=3, filter={"chunk_type": chunk_type, "language": query_lang})
#             for r in hits:
#                 if r.page_content not in seen:
#                     seen.add(r.page_content)
#                     results.append(r)
#     else:
#         k = 3 if mode == "holistic" else 5
#         results = db.similarity_search(query, k=k, filter={"chunk_type": mode, "language": query_lang})

#     return {
#         "mode_used": mode,
#         "language_detected": query_lang,
#         "total_results": len(results),
#         "results": [
#             {
#                 "content": r.page_content,
#                 "metadata": r.metadata
#             }
#             for r in results
#         ]
#     }
