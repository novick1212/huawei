import asyncio
import json
from datetime import datetime
from typing import Dict, List, AsyncGenerator

from langchain.schema import HumanMessage, AIMessage
from langchain_core.messages import AIMessageChunk, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from pydantic import SecretStr

from backend.mcp_tools import McpClient
from model.models import ChatSession, Message, ChatRequest, ChatResponse

DATE_FORMAT = "%Y-%m-%d %H:%M:%S.%f"
PROMPT = '''
你是我的智能差旅助手，需要帮助我预订机票、酒店，规划行程，并提供差旅政策咨询。
'''

class SessionManager:
    def __init__(self):
        self.sessions: Dict[str, ChatSession] = {}

    async def create_session(self) -> ChatSession:
        create_time = datetime.strftime(datetime.now(), DATE_FORMAT)
        session_id = f"session_{create_time}"
        new_session = ChatSession(
            session_id=session_id,
            session_name=f"新对话-{len(self.sessions) + 1}",
            created_at=create_time,
            messages=[]
        )
        self.sessions[session_id] = new_session
        return new_session

    async def get_session(self, session_id: str) -> ChatSession:
        return self.sessions.get(session_id)

    async def list_sessions(self) -> List[ChatSession]:
        return sorted(
            list(self.sessions.values()),
            key=lambda x: datetime.strptime(x.created_at, DATE_FORMAT),
            reverse=True
        )

    async def rename_session(self, session_id: str, new_name: str):
        if session_id in self.sessions:
            self.sessions[session_id].session_name = new_name

    async def delete_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]

class ChatManager:
    def __init__(self):
        self.session_manager = ________()  # 1. 会话管理模块
        self.llm_config = {
            "deepseek-v3-250324": {
                "model": ________,  # 2. 模型名称
                "api_base": ________,  # 3. API基础地址
                "api_key": SecretStr(________)  # 4. API密钥
            }
        }
        self.llm_clients = {}
        for model_name in self.llm_config:
            config = self.llm_config.get(model_name)
            self.llm_clients[model_name] = ________(  # 5. LLM客户端类
                model=config["model"],
                base_url=config["api_base"],
                api_key=config["api_key"],
                temperature=________,  # 6. 温度参数
                max_tokens=________,  # 7. 最大token数
                timeout=________,  # 8. 超时时间
                max_retries=________,  # 9. 最大重试次数
                streaming=________  # 10. 是否启用流式
            )
        self.default_llm_client = self.llm_clients[________]  # 11. 默认模型
        self.mcp_client = ________()   # 12. 工具调用客户端

    def _get_llm(self, model_name: str):
        return self.llm_clients.get(model_name, ________)  # 13默认客户端

    """构建LangChain ReAct Agent"""
    async def get_agent(self, model_name: str):
        chat_model = self.________(model_name)  # 1. 获取模型方法
        # 使用langgraph创建Agent
        return ________(chat_model, await self.________.________())  # 2. 创建Agent函数，3. 工具客户端，4. 获取工具方法       
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """非流式聊天接口"""
        session = self.session_manager.sessions.get(request.session_id)
        if not session:
            raise Exception(f"session {request.session_id} not exist")

        # 准备LangChain消息格式
        langchain_messages = []
        for msg in session.messages:
            if msg.role == "user":
                langchain_messages.append(HumanMessage(content=msg.content))
            else:
                langchain_messages.append(AIMessage(content=msg.content))

        # 添加新用户消息
        user_message = Message(role="user", content=request.message)
        session.messages.append(user_message)
        langchain_messages.append(HumanMessage(content=request.message))

        # 调用模型
        llm = self._get_llm(request.model)
        ai_response = await llm.agenerate([langchain_messages])
        ai_message_content = ai_response.generations[0][0].text

        # 保存AI回复
        ai_message = Message(role="assistant", content=ai_message_content)
        session.messages.append(ai_message)

        return ChatResponse(
            session_id=session.session_id,
            response=ai_message_content,
            session_name=session.session_name,
            tokens_used=ai_response.llm_output["token_usage"]["total_tokens"]
        )

    async def chat_stream(self, request: ChatRequest) -> AsyncGenerator[str, None]:
        """流式聊天接口"""
        session = self.session_manager.sessions.get(request.session_id)
        if not session:
            yield "data: " + json.dumps({"error": f"session {request.session_id} not exist"}, ensure_ascii=False) + "\n\n"
            return

        # 准备LangChain消息格式
        langchain_messages = []
        for msg in session.messages:
            if msg.role == "user":
                langchain_messages.append(HumanMessage(content=msg.content))
            else:
                langchain_messages.append(AIMessage(content=msg.content))

        # 添加新用户消息
        time_now = datetime.strftime(datetime.now(), "%Y-%m-%d %H:%M:%S")
        user_message = Message(role="user", content=PROMPT + f"当前时间：{time_now}\n" + f"{request.message}")
        session.messages.append(user_message)
        langchain_messages.append(HumanMessage(content=request.message))

        # 调用模型获取流式响应
        agent = await self.get_agent(request.model)
        full_response = ""

        # 创建一个临时列表保存消息块
        # message_chunks = []
        async for msg, graph in agent.astream({"messages": langchain_messages}, stream_mode="messages"):
            print(msg)
            if type(msg) == AIMessageChunk:
                msg: AIMessageChunk
                additional_kwargs = msg.additional_kwargs
                if additional_kwargs:
                    tool_name = additional_kwargs["tool_calls"][0]["function"]["name"]
                    if tool_name:
                        # 生成调用工具的请求体
                        msg_body = json.dumps({"chunk": f"{tool_name} 发起调用...\n\n"}, ensure_ascii=False)
                        yield f"data: {msg_body}\n\n"
                    else:
                        # 生成调用工具的请求体的中间过程
                        msg_body = json.dumps({"chunk": ""}, ensure_ascii=False)
                        yield f"data: {msg_body}\n\n"
                else:
                    # 模型真实响应
                    content = msg.content
                    full_response += content
                    msg_body = json.dumps({"chunk": content}, ensure_ascii=False)
                    yield f"data: {msg_body}\n\n"
                    await asyncio.sleep(0.02)
            else:
                # 完成工具调用，工具的响应体
                msg: ToolMessage
                tool_name = msg.name
                msg_body = json.dumps({"chunk": f"{tool_name} 调用完成！\n\n"}, ensure_ascii=False)
                yield f"data: {msg_body}\n\n"

        # 流结束后保存完整消息
        ai_message = Message(role="assistant", content=full_response)
        session.messages.append(ai_message)

        # 发送结束信号
        msg_body = json.dumps({"done": True, "full_response": full_response}, ensure_ascii=False)
        yield f"data: {msg_body}\n\n"
