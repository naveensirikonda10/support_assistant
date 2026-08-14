from fastapi import FastAPI
from app.models import AskResponse, AskRequest
from app.graph import graph

app = FastAPI()


@app.get("/")
def home():
    return {
        "message": "Zepto Support Assistant is running"
    }


@app.post("/ask", response_model=AskResponse)
def ask(data: AskRequest):

    result = graph.invoke(
        {
            "query": data.query
        }
    )

    return AskResponse(
        answer=result["answer"],
        sources=result["sources"],
        confidence=result["confidence"]
    )