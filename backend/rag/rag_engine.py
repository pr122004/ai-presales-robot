import google.generativeai as genai
from pathlib import Path
from .config import GEMINI_API_KEY, INDEX_FILE, PDF_DIR
from .retriever import retrieve_top_k
from .embeddings import embed_query  

genai.configure(api_key=GEMINI_API_KEY)


_llm = genai.GenerativeModel("gemini-2.0-flash")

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
        self.refresh_chunks(chunks)

    def answer(self, user_id: str, query: str, last_car: str = None, history=None):
        """
        Full RAG pipeline with fallback:
        1. Try answering STRICTLY from retrieved context
        2. If context missing or answer uncertain → fallback to open Gemini
        """


        hits = retrieve_top_k(query, k=5)
        context_chunks = []

        for h in hits:
            idx = h["index"]
            if 0 <= idx < len(self.chunks):
                context_chunks.append(self.chunks[idx])

        context_text = "\n\n".join(context_chunks[:5]) if context_chunks else ""

        history_text = ""
        if history:
            for m in history[-6:]:
                prefix = "User" if m["role"] == "user" else "Assistant"
                history_text += f"{prefix}: {m['content']}\n"


        system_instructions = (
            "You are a TATA car showroom assistant robot which is capable of navigation in car showroom only based on user requirements.\n"
            "Use the provided context as the primary source to answer factual queries such as mileage, features, pricing, specs, etc. You CAN use the conversation history to maintain natural dialogue.\n"
            "If the answer is NOT found in the context, say exactly:\n"
            "If you are asked about non-TATA cars, politely refuse and recommend only TATA cars.\n"
            "If you are asked about specifc tata car model, be specific to that don't recommned other models unless asked or necessary.\n"
            "'I am not sure based on the provided data.'\n"
            "Output MUST be in plain text only. Do NOT use markdown, bold, italics or asterisks.\n"
        )

        if last_car:
            system_instructions += f"The user was previously asking about the model {last_car}.\n"

        rag_prompt = f"""
{system_instructions}

Context:
{context_text}

Recent Conversation:
{history_text}

User Query:
{query}

Your Answer (Context-Only):
"""

        try:
            resp = _llm.generate_content(rag_prompt)
            rag_answer = resp.text.strip()
        except Exception:
            rag_answer = ""


        rag_failed = False

        if len(context_chunks) == 0:
            rag_failed = True

        if rag_answer == "":
            rag_failed = True

        LOW_CONFIDENCE_PHRASES = [
            "not sure based on the provided data",
            "not sure",
            "cannot find",
            "no information",
            "don't have data",
            "not in the context",
        ]

        if any(p in rag_answer.lower() for p in LOW_CONFIDENCE_PHRASES):
            rag_failed = True

        if rag_failed:
            try:
                fallback_prompt = f"""
Do NOT use any markdown. Do NOT use asterisks. Output plain text only.
You are a highly skilled automotive expert at Tata Motors car showroom.
Answer the following query using your general automotive knowledge about tata cars and recommend only tata cars, NO OTHER BRANDS.
Be accurate, helpful, and concise and short.

User Query:
{query}

Your Answer:
"""
                fallback_resp = _llm.generate_content(fallback_prompt)
                fallback_answer = fallback_resp.text.strip()

                return {
                    "text": fallback_answer,
                    "used_rag": False,
                    "fallback_used": True
                }

            except Exception as e:
                print("Fallback error:", e)
                return {
                    "text": "I'm unable to retrieve this information right now.",
                    "used_rag": False,
                    "fallback_used": False
                }

        return {
            "text": rag_answer,
            "used_rag": True,
            "fallback_used": False
        }
