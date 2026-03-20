#--coding:utf-8--
from pydantic import BaseModel
from typing import List, Dict, Optional

class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatSession(BaseModel):
    session_id: str
    session_name: str
    created_at: str
    messages: List[Message]
    metadata: Dict[str, str] = {}

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None  # 为空时创建新会话
    model: str = "deepseek-v3-250324"  # 默认模型

class ChatResponse(BaseModel):
    session_id: str
    response: str
    session_name: str
    tokens_used: int