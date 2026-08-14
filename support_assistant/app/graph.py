import os
from typing import TypedDict, List

from langgraph.graph import StateGraph, END

from app.retriever import retrieve
from app.models import OutputSchema, ErrorResponse


MOCK_LLM = os.getenv("MOCK_LLM", "1")


class GraphState(TypedDict):
    query: str
    intent: str
    answer: str
    sources: List[str]
    confidence: float


KEYWORDS = [
    "delivery",
    "return",
    "refund",
    "membership",
    "tracking",
    "cancel",
    "gift card",
    "support hours",
]


def classify_intent(state: GraphState):
    query = state["query"].lower()

    if any(keyword in query for keyword in KEYWORDS):
        state["intent"] = "policy_question"
    else:
        state["intent"] = "general_question"

    return state


def retrieve_and_answer(state: GraphState):
    result = retrieve(state["query"])

    docs = result["documents"][0]
    ids = result["ids"][0]

    snippet = docs[0][:200]

    # MOCK MODE (required path)
    if MOCK_LLM == "1":

        state["answer"] = (
            f"Based on the retrieved context: {snippet}"
        )

        state["sources"] = ids
        state["confidence"] = 1.0

        return state

    # OPTIONAL REAL LLM PATH
    response = {
        "answer": snippet,
        "sources": ids,
        "confidence": 1.0,
    }

    output = None

    for attempt in range(3):
        try:
            output = OutputSchema.model_validate(response)
            break

        except Exception:
            if attempt == 2:
                output = ErrorResponse(
                    answer="Validation failed.",
                    sources=[],
                    confidence=0.0,
                )

    state["answer"] = output.answer
    state["sources"] = output.sources
    state["confidence"] = output.confidence

    return state


def direct_answer(state: GraphState):

    if MOCK_LLM == "1":
        state["answer"] = (
            "I can only answer questions "
            "about Zepto policies right now."
        )

    else:
        state["answer"] = (
            "General question support is "
            "available only in LLM mode."
        )

    state["sources"] = []
    state["confidence"] = 1.0

    return state


def route_query(state: GraphState):
    return state["intent"]


builder = StateGraph(GraphState)

builder.add_node(
    "classify_intent",
    classify_intent,
)

builder.add_node(
    "retrieve_and_answer",
    retrieve_and_answer,
)

builder.add_node(
    "direct_answer",
    direct_answer,
)

builder.set_entry_point("classify_intent")

builder.add_conditional_edges(
    "classify_intent",
    route_query,
    {
        "policy_question": "retrieve_and_answer",
        "general_question": "direct_answer",
    },
)

builder.add_edge("retrieve_and_answer", END)
builder.add_edge("direct_answer", END)

graph = builder.compile()