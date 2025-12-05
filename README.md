# 🚗 AI Showroom Assistant – Presales Intelligence System

An AI-powered presales solution designed for automobile showrooms to enhance customer engagement, automate car-related queries, and provide real-time intelligent assistance.

This system combines **RAG (Retrieval-Augmented Generation)**, **Gemini AI fallback**, **FastAPI backend**, **Firebase user context**, and **frontend integration** to deliver a smooth, context-aware conversational experience.

---

## ✨ Key Features

### 🔍 **1. Hybrid RAG + Gemini AI Intelligence**
- Extracts accurate information from uploaded official car brochures/PDFs.
- If PDF has no relevant info → system automatically falls back to **Gemini AI**.
- Ensures **zero hallucination** with strict RAG-first strategy.

### 🧠 **2. User Context Memory (Firebase)**
Stores and updates:
- User message history  
- Last discussed car model  
- Navigation state (`navigating=true/false`)  
- User metadata (name, email, phone)

System remembers context between messages for a natural conversation flow.

### 🧭 **3. Smart Navigation Mode**
Triggers navigation only when user says:

```
show me <car name>
navigate to <car name>
take me to <car name>
i want to see <car name>
please show me <car name>
```

While navigating:
- Assistant will ONLY reply:  
  **“Navigating to <model>, follow me!”**
- No RAG, no fallback, no normal chat allowed.

### 📝 **4. PDF Upload & Auto Indexing**
Admin can upload brochures via:
```
POST /upload-pdf
```

System will:
- Extract text  
- Chunk the data  
- Create embeddings  
- Regenerate retrieval index  

New knowledge becomes instantly searchable.

### 🗣 **5. Real-time Conversational Assistant**
Supports:
- Mileage queries  
- Feature comparisons  
- Variant/price information  
- Ruggedness/off-road suggestions  
- Car recommendations based on needs  

All while maintaining conversation continuity.

---

## 🧰 Tech Stack

### **Backend**
- FastAPI (Python)
- Firebase Realtime Database
- Google Gemini (Flash / Pro)
- Retrieval & Embedding Engine (Custom)
- RAGEngine with fallback logic

### **Frontend**
- React
- Tailwind CSS

---

## 📡 API Endpoints

### **Create User**
```
POST /create-user
```

### **Chat With AI**
```
POST /chat
{
  "userId": "...",
  "message": "..."
}
```

### **Upload Car Brochure PDF**
```
POST /upload-pdf
```

### **System Health**
```
GET /health
```

---

## 🧠 RAG + Gemini Fallback Logic

1. Retrieve top-k relevant chunks from brochure PDFs  
2. Generate STRICT AI answer using only these chunks  
3. If:
   - No chunks found  
   - RAG answer uncertain  
   → Switch to Gemini fallback (open knowledge)

4. Return JSON:
```json
{
  "text": "...",
  "used_rag": true/false,
  "fallback_used": true/false
}
```

---

/
```



## 🚀 Running the Backend

### 1. Install dependencies
```
pip install -r requirements.txt
```

### 2. Start FastAPI server
```
uvicorn app:app --reload
```

---

## 📈 Use Cases

✔ Presales automation  
✔ Customer decision assistance  
✔ Walk-in & online showroom assistance  
✔ Car feature search and comparison  
✔ Instant question answering  
✔ Lead qualification and context tracking  

---


