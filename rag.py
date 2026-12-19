
import uuid
import chromadb

from google import genai

from config import (
    GOOGLE_API_KEY,
    CHROMA_DIR,
    COLLECTION_NAME,
    TOP_K
)

from gemini_client import generate_response


# ==========================================
# INITIALIZE GOOGLE GEMINI CLIENT
# ==========================================

client = genai.Client(api_key=GOOGLE_API_KEY)

EMBEDDING_MODEL = "gemini-embedding-001"


# ==========================================
# INITIALIZE CHROMADB
# ==========================================

chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = chroma_client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# ==========================================
# GENERATE GOOGLE EMBEDDINGS
# ==========================================

def generate_embeddings(texts):

    embeddings = []

    # Process batches
    for start in range(0, len(texts), 50):

        batch = texts[start:start + 50]

        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch
        )

        if not response.embeddings:
            raise ValueError("Gemini returned no embeddings.")

        embeddings.extend([
            item.values for item in response.embeddings
        ])

    return embeddings


# ==========================================
# ADD DOCUMENTS
# ==========================================

def add_documents(chunks, filename):

    if not chunks:
        return 0

    embeddings = generate_embeddings(chunks)

    ids = [
        str(uuid.uuid4()) for _ in chunks
    ]

    metadatas = [
        {
            "source": filename,
            "chunk": i
        }
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


# ==========================================
# RETRIEVE DOCUMENTS
# ==========================================

def retrieve_documents(question, top_k=TOP_K):

    if collection.count() == 0:
        return []

    query_embedding = generate_embeddings([question])

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    return results.get("documents", [[]])[0]


# ==========================================
# CAMPUS CHAT
# ==========================================

def campus_chat(question):

    context_documents = retrieve_documents(question)

    if not context_documents:

        return (
            "I don't have campus-specific documents available yet. "
            "Please upload relevant campus information first."
        )

    context = "\n\n".join(context_documents)

    prompt = f"""
You are an intelligent AI Campus Life Assistant.

Use the campus information below to answer the student's question.

CAMPUS INFORMATION:
{context}

STUDENT QUESTION:
{question}

INSTRUCTIONS:
1. Answer in simple and clear language.
2. Give student-friendly responses.
3. Use campus information as your primary source.
4. Never invent college rules, fees or timings.
5. If information is unavailable, clearly mention it.
6. Use bullet points wherever useful.

ANSWER:
"""

    return generate_response(prompt)

