<!-- Project overview -->
This project implements a Retrieval-Augmented Generation (RAG) pipeline for Zepto customer support.

The application loads policy documents, converts them into embeddings using Sentence Transformers, stores them in ChromaDB, retrieves the most relevant information, and generates a response using LangGraph.

The project runs entirely in offline mode by default (MOCK_LLM=1).

<!-- Project structure -->
support_assistant/
│
├── app/
│   ├── __init__.py
│   ├── graph.py
│   ├── main.py
│   ├── models.py
│   ├── prompts.py
│   └── retriever.py
│
├── docs/
│   ├── doc_01.txt
│   ├── doc_02.txt
│   ├── doc_03.txt
│   ├── doc_04.txt
│   ├── doc_05.txt
│   ├── doc_06.txt
│   ├── doc_07.txt
│   └── doc_08.txt
│
├── chromadb/
├── Dockerfile
├── requirements.txt
└── README.md

<!-- Architecture -->
Documents
    │
    ▼
Sentence Transformer
(all-MiniLM-L6-v2)
    │
    ▼
ChromaDB
(Vector Store)
    │
    ▼
LangGraph
    │
    ├── classify_intent
    │
    ├── retrieve_and_answer
    │
    └── direct_answer
    │
    ▼
FastAPI
    │
    ▼
JSON Response

<!-- Pipeline description -->
INGESTION
The eight Zepto policy documents are loaded from the docs directory.

EMBEDDING
The SentenceTransformer model (all-MiniLM-L6-v2) converts each document into a vector embedding.

RETRIEVAL
The embeddings are stored in ChromaDB.

The retrieve() function performs similarity searches and returns the three most relevant documents.

GENERATION
LangGraph determines whether the query is a policy-related question.

The graph contains three nodes:

classify_intent
retrieve_and_answer
direct_answer

<!-- MOCK LLM -->

By default:

MOCK_LLM=1

No external API calls are made.

Mock mode

classify_intent

Uses keyword matching.

retrieve_and_answer

Returns:
Based on the retrieved context: ...

direct_answer

Returns:
I can only answer questions about Zepto policies right now.

Running the application

Install dependencies:

pip install -r requirements.txt

Run the server:

uvicorn app.main:app --reload

Open:

http://127.0.0.1:8000/docs
Example 1 (policy question)

Request:

{
  "query": "What is the refund policy?"
}

Response:

{
  "answer": "Based on the retrieved context: ...",
  "sources": [
    "doc_02.txt"
  ],
  "confidence": 1.0
}
Example 2 (general question)

Request:

{
  "query": "Who won the World Cup?"
}

Response:

{
  "answer": "I can only answer questions about Zepto policies right now.",
  "sources": [],
  "confidence": 1.0
}
Docker

Build the image:

docker build -t zepto-support .

Run the container:

docker run -p 8000:8000 zepto-support