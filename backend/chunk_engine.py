# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_core.documents import Document

# def chunk_documents(elements):

#     docs = []

#     for el in elements:

#         # if element is dict
#         if isinstance(el, dict):

#             content = str(el.get("content", ""))

#             metadata = {
#                 "type": el.get("category", "unknown"),
#                 "source": el.get("metadata", {}).get("filename", "unknown")
#             }
 
#         # if element is object (like from Unstructured)
#         else:

#             content = str(el)

#             metadata = {
#                 "type": getattr(el, "category", "unknown"),
#                 "source": getattr(getattr(el, "metadata", None), "filename", "unknown")
#             }

#         docs.append(Document(page_content=content, metadata=metadata))

#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=800,
#         chunk_overlap=150
#     )

#     return splitter.split_documents(docs)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from collections import defaultdict
import re

INDONESIAN_KEYWORDS = {
    "dan", "yang", "di", "ini", "itu", "dengan", "untuk", "tidak", "ada",
    "pada", "dari", "ke", "adalah", "dalam", "akan", "juga", "bisa", "atau",
    "saya", "kami", "anda", "mereka", "sudah", "belum", "karena", "jika",
    "bahwa", "oleh", "seperti", "setelah", "sebelum", "antara", "tersebut"
}

def detect_language(text: str) -> str:
    words = set(re.findall(r'\b\w+\b', text.lower()))
    indonesian_hits = len(words & INDONESIAN_KEYWORDS)
    return "id" if indonesian_hits >= 3 else "en"

def chunk_documents(elements):

    ID_SEPARATORS = ["\n\n", "\n", ". ", ", ", " ", ""]
    EN_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]

    file_groups = defaultdict(list)

    for el in elements:
        if isinstance(el, dict):
            content = str(el.get("content", ""))
            meta = el.get("metadata", {})
            source = meta.get("filename", "unknown")
            page = meta.get("page_number") or 1       # ← fix
            el_type = el.get("category", "unknown")
        else:
            content = str(el)
            el_meta = getattr(el, "metadata", None)
            source = getattr(el_meta, "filename", "unknown")
            page = getattr(el_meta, "page_number", None) or 1  # ← fix
            el_type = getattr(el, "category", "unknown")

        file_groups[source].append({
            "content": content,
            "page": page,
            "type": el_type
        })

    all_docs = []

    for source, items in file_groups.items():

        items.sort(key=lambda x: x["page"] if x["page"] is not None else 0)  # ← fix

        full_text = "\n\n".join([i["content"] for i in items if i["content"].strip()])
        if not full_text.strip():
            continue  # skip empty files

        lang = detect_language(full_text)

        # 1. Holistic chunk
        all_docs.append(Document(
            page_content=full_text,
            metadata={
                "source": source,
                "chunk_type": "holistic",
                "page": "all",
                "total_pages": max((i["page"] for i in items), default=1),
                "language": lang,
            }
        ))

        # 2. Per-page chunks
        page_groups = defaultdict(list)
        for item in items:
            page_groups[item["page"]].append(item["content"])

        for page_num, page_contents in sorted(page_groups.items()):
            page_text = "\n\n".join([c for c in page_contents if c.strip()])
            if page_text.strip():
                all_docs.append(Document(
                    page_content=page_text,
                    metadata={
                        "source": source,
                        "chunk_type": "per_page",
                        "page": page_num,
                        "total_pages": max((i["page"] for i in items), default=1),
                        "language": detect_language(page_text),
                    }
                ))

        # 3. Semantic chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,
            chunk_overlap=400,
            separators=ID_SEPARATORS if lang == "id" else EN_SEPARATORS
        )

        semantic_chunks = splitter.split_documents(
            [Document(page_content=full_text, metadata={"source": source})]
        )

        for i, chunk in enumerate(semantic_chunks):
            chunk.metadata.update({
                "source": source,
                "chunk_type": "semantic",
                "chunk_index": i,
                "total_chunks": len(semantic_chunks),
                "language": detect_language(chunk.page_content),
            })
            all_docs.append(chunk)

    return all_docs