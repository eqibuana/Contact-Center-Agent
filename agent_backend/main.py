import requests
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from graph_agent import run_agent
from pydantic import BaseModel

app = FastAPI()

class ChatRequest(BaseModel):
    query: str

@app.get("/")
def home():
    return {"status": "Contact Center AI Agent for Permata Bank"}


# @app.post("/chat")
# def chat(req: ChatRequest):

#     query = req.query

#     result = run_agent(query)

#     return {
#         "question": query,
#         "answer":   result.get("answer", ""),
#         "sources":  result.get("sources", {}),
#     }
@app.post("/chat")
def chat(req: ChatRequest):
    try:
        result = run_agent(req.query)

        return {
            "question": req.query,
            "answer": result.get("answer", ""),
            "sources": result.get("sources", {}),
        }

    except Exception as e:
        return {
            "question": req.query,
            "answer": "Internal server error",
            "sources": {},
        }