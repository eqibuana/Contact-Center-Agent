from langgraph.graph import StateGraph, START, END
from state          import AgentState
from language_detect import detect_language_node
from retrieve_node  import retrieve_node
from generate_node  import generate_node


# ── Build graph ───────────────────────────────────────────────────────────────
graph = StateGraph(AgentState)

# ── Register nodes ────────────────────────────────────────────────────────────
graph.add_node("language_detect", detect_language_node)
graph.add_node("retrieve",        retrieve_node)
graph.add_node("generate",        generate_node)

# ── Define flow ───────────────────────────────────────────────────────────────
#
#   START
#     │
#     ▼
#   language_detect   ← detects "id" or "en", sets state["language"]
#     │
#     ▼
#   retrieve          ← expands query with LLM synonyms, searches FAISS
#     │                 sets state["context"] and state["sources"]
#     ▼
#   generate          ← builds numbered context, generates answer with citations
#     │                 sets state["answer"]
#     ▼
#   END
#
graph.add_edge(START,             "language_detect")
graph.add_edge("language_detect", "retrieve")
graph.add_edge("retrieve",        "generate")
graph.add_edge("generate",        END)

# ── Compile ───────────────────────────────────────────────────────────────────
agent = graph.compile()


# def run_agent(question: str) -> dict:
#     """
#     Run the full RAG pipeline and return both answer and sources.
#     Returns dict with keys: answer, sources, question, language, context
#     """
#     result = agent.invoke({
#         "question": question,
#         "language": "",    # filled by language_detect node
#         "context":  [],    # filled by retrieve node
#         "sources":  {},    # filled by retrieve node
#         "answer":   "",    # filled by generate node
#     })

#     # Return full result so main.py can access answer + sources
#     return result

def run_agent(question: str) -> dict:
    try:
        result = agent.invoke({
            "question": question,
            "language": "",
            "context": [],
            "sources": {},
            "answer": "",
        })

        return result

    except Exception as e:
        print(f"[run_agent ERROR] {e}")

        return {
            "question": question,
            "answer": "System error. Please try again.",
            "context": [],
            "sources": {},
            "language": "en",
        }