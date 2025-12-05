from typing import List, Dict, Optional
from pydantic import BaseModel

class ChatRequest(BaseModel):
    userId: str
    message: str

class CreateUserRequest(BaseModel):
    username: str
    email: str
    phone: str

class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class UserContext(BaseModel):
    username: str
    email: str
    phone: str
    last_car: Optional[str] = None
    history: List[Message] = []
    navigating: bool = False
