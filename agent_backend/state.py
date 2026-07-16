# from typing import TypedDict, List

# class AgentState(TypedDict):
#     question: str
#     language: str
#     context: List[str]
#     answer: str

# from typing import TypedDict, List, Dict

# class AgentState(TypedDict):
#     question: str
#     language: str
#     context:  List[str]
#     sources:  Dict[str, str]   # {"1": "snippet...", "2": "snippet..."}
#     answer:   str

from typing import TypedDict, List, Dict, Any

class AgentState(TypedDict):
    question: str          # customer question
    language: str          # detected language: "id" or "en"
    context:  List[str]    # retrieved document chunks
    sources:  Dict[str, Any]  # {"1": {"snippet": ..., "filename": ...}}
    answer:   str          # final generated answer