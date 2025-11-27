import google.generativeai as genai
from pathlib import Path
from .config import GEMINI_API_KEY, INDEX_FILE, PDF_DIR
from .retriever import retrieve_top_k
from .embeddings import embed_query  # ensures genai configured

genai.configure(api_key=GEMINI_API_KEY)
_llm = genai.GenerativeModel("gemini-2.0-flash")

# We'll store chunk texts in memory, loaded once when index exists
CHUNK_STORE_FILE = Path(INDEX_FILE).with_suffix(".chunks.txt")

def load_chunk_store():
    if not CHUNK_STORE_FILE.exists():
        return []
    with open(CHUNK_STORE_FILE, "r", encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]

def save_chunk_store(chunks):
    with open(CHUNK_STORE_FILE, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(c.replace("\n", " ") + "\n")

class RAGEngine:
    def __init__(self):
        self.chunks = load_chunk_store()

    def refresh_chunks(self, chunks):
        self.chunks = chunks
        save_chunk_store(chunks)

    def set_chunks_from_pdfs(self, chunks):
        # call this when rebuilding index
        self.refresh_chunks(chunks)

    def answer(self, user_id: str, query: str, last_car: str = None, history=None):
        """
        history: list of dicts { "role": "user"/"assistant", "content": str }
        """
        # retrieve
        hits = retrieve_top_k(query, k=5)
        context_chunks = []
        for h in hits:
            idx = h["index"]
            if 0 <= idx < len(self.chunks):
                context_chunks.append(self.chunks[idx])

        context_text = "\n\n".join(context_chunks[:5]) if context_chunks else ""

        # Build conversation context string
        history_text = ""
        if history:
            for m in history[-6:]:  # last 6 messages
                prefix = "User" if m["role"] == "user" else "Assistant"
                history_text += f"{prefix}: {m['content']}\n"

        system_instructions = (
            "You are a car showroom assistant. "
            "Answer politely, briefly, and to-the-point. "
            "Use ONLY the provided context for facts like specs, features, and prices. "
            "If the answer is not in the context, say you are not sure or suggest talking to a sales executive."
        )

        if last_car:
            system_instructions += f" The user was recently asking about the car model {last_car}."

        prompt = f"""
{system_instructions}

Context:
{context_text}

Recent Conversation:
{history_text}

User Query:
{query}

Your Answer:
"""

        try:
            resp = _llm.generate_content(prompt)
            text = resp.text.strip()
            return {
                "text": text or "I'm not sure about that, please check with the sales executive.",
                "used_rag": bool(context_chunks),
            }
        except Exception as e:
            print("RAGEngine error:", e)
            return {
                "text": "I'm facing some issues answering right now. Please try again later.",
                "used_rag": False,
            }
