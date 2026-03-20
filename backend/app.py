#--coding:utf-8--
import json
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from starlette.middleware.cors import CORSMiddleware

from backend.chat_manager import ChatManager
from model.models import ChatRequest, ChatSession

app = FastAPI(
    title="差旅助手",
    description="基于LangChain的多会话差旅助手",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

chat_manager = ________()  # 创建聊天管理器实例
session_manager = chat_manager.________  # 获取会话管理器


@app.post("/chat/stream")
async def chat_stream_endpoint(request: ChatRequest):
    """流式聊天接口"""
    async def generate_stream() -> AsyncGenerator[str, None]:
        try:
            async for chunk in chat_manager.chat_stream(request):
                yield chunk
        except Exception as e:
            error_msg = {"error": str(e)}
            yield f"data: {json.dumps(error_msg)}\n\n"
            yield "event: error\n"  # 可选：发送错误事件
            yield "\n"  # SSE消息结束
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # 防止Nginx缓冲
        }
    )


@app.get("/sessions", response_model=list[ChatSession])
async def list_sessions():
    return await session_manager.list_sessions()


@app.get("/sessions/new", response_model=ChatSession)
async def create_session():
    return await session_manager.create_session()


@app.get("/sessions/info", response_model=ChatSession)
async def get_session(session_id: str):
    return await session_manager.get_session(session_id)


@app.get("/sessions/rename")
async def rename_session(session_id: str, new_name: str):
    await session_manager.rename_session(session_id, new_name)
    return {"status": "success"}


@app.delete("/sessions/session")
async def delete_session(session_id: str):
    await session_manager.delete_session(session_id)
    return {"status": "success"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=端口)
