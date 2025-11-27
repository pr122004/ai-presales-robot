from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict
import uuid
import time
import os
import firebase_admin
from firebase_admin import credentials, db
from dotenv import load_dotenv
from pathlib import Path

from rag.config import FIREBASE_DB_URL, PDF_DIR
from rag.index_builder import rebuild_index, chunk_text, extract_text_from_pdf
from rag.rag_engine import RAGEngine
from models.user_context import ChatRequest, CreateUserRequest, Message

app = FastAPI()

# CORS (allow everything in prototype)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()
cred = credentials.Certificate("firebase-creds.json")
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {'databaseURL': FIREBASE_DB_URL})

db_root = db.reference("/")
rag_engine = RAGEngine()

# Car model mapping (same idea as before)
CAR_MODEL_MAP = {
    "Harrier": 1,
    "Nexon": 2,
    "Safari": 3,
    "Punch": 4
}

def get_user_ref(user_id: str):
    return db.reference(f"users/{user_id}")

def get_user_context(user_id: str):
    ref = get_user_ref(user_id)
    data = ref.get() or {}
    # history stored as list of dicts? we assume
    history = data.get("history", [])
    return data, history

def update_user_context(user_id: str, username=None, email=None, phone=None, last_car=None, history=None):
    ref = get_user_ref(user_id)
    update_data: Dict = {}
    if username is not None:
        update_data["username"] = username
    if email is not None:
        update_data["email"] = email
    if phone is not None:
        update_data["phone"] = phone
    if last_car is not None:
        update_data["last_car"] = last_car
    if history is not None:
        update_data["history"] = history
    if update_data:
        ref.update(update_data)


@app.post("/create-user")
async def create_user(payload: CreateUserRequest):
    user_id = str(uuid.uuid4())
    try:
        db.reference(f"users/{user_id}").set({
            "username": payload.username,
            "email": payload.email,
            "phone": payload.phone,
            "created_at": int(time.time() * 1000),
            "active": True,
            "last_car": None,
            "history": [],
        })
        return {"userId": user_id, "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
async def chat(payload: ChatRequest):
    user_id = payload.userId
    message = payload.message.strip()

    if not message:
        raise HTTPException(status_code=400, detail="Empty message")

    # reset phrases similar to your old logic
    reset_phrases = ["start fresh", "new query", "forget previous"]
    user_ref = get_user_ref(user_id)
    user_data = user_ref.get() or {}

    if message.lower() in reset_phrases:
        update_user_context(user_id, last_car=None, history=[])
        return {"response": "I've cleared the previous context. How can I assist you?"}

    # Fetch context
    user_data, history = get_user_context(user_id)
    last_car = user_data.get("last_car")

    # Build history list as {role, content}
    hist_msgs = history if isinstance(history, list) else []

    # Add current user message to history
    hist_msgs.append({"role": "user", "content": message})

    # Call RAG engine
    rag_result = rag_engine.answer(user_id=user_id, query=message, last_car=last_car, history=hist_msgs)

    bot_text = rag_result["text"]

    # naive car detection from query for last_car
    for car_name in CAR_MODEL_MAP.keys():
        if car_name.lower() in message.lower():
            last_car = car_name
            break

    # Append bot response to history
    hist_msgs.append({"role": "assistant", "content": bot_text})

    # Save back to Firebase
    update_user_context(user_id, last_car=last_car, history=hist_msgs)

    return {"response": bot_text}


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Public route for prototype.
    Upload a PDF, store it to pdfs/, then rebuild the index from all PDFs.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    save_path = PDF_DIR / file.filename
    try:
        content = await file.read()
        with open(save_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving PDF: {e}")

    # rebuild index
    try:
        # Rebuild embeddings + index + chunk store
        success = rebuild_index()
        if not success:
            raise HTTPException(status_code=500, detail="No text extracted from PDFs")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error rebuilding index: {e}")

    return {"status": "ok", "message": "PDF uploaded and index rebuilt."}


@app.get("/health")
async def health():
    return {"status": "ok"}
