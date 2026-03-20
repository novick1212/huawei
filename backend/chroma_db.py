import os
from typing import List

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import SecretStr
from fastmcp import FastMCP

from backend.local_documents import AdvancedDocumentLoader


class ChromaKnowledgeBase:

# --------------------To Do:完成下面的代码-----------------------
    def __init__(self, persist_dir: str = None):
        self.persist_dir = persist_dir or "./chroma_knowledge"
        self.embedding = ________(  # 1. 嵌入模型类
            model=________,  # 2. 模型名称
            dimensions=________,  # 3. 向量维度
            #api-key根据实际情况修改
            api_key=SecretStr(________),  # 4. API密钥
            #根据实际情况修改
            base_url=________,  # 5. API地址
            check_embedding_ctx_length=________  # 6. 上下文检查
        )
        self.text_splitter = ________(  # 7. 文本分割器类
            chunk_size=________,  # 8. 分块大小
            chunk_overlap=________,  # 9. 重叠大小
            length_function=________,  # 10. 长度函数
            is_separator_regex=________,  # 11. 正则分隔符
           # chunk_size=10
        )
        self.vector_db = None
        self.batch_size = ________  # 12. 批处理大小
# ---------------------------------------------------------------
        # 创建目录
        os.makedirs(self.persist_dir, exist_ok=True)

        # 检查并加载现有知识库
        if self._knowledge_base_exists():
            self._load_vector_db()

    def _knowledge_base_exists(self) -> bool:
        """检查知识库是否存在"""
        return os.path.exists(self.persist_dir) and any(
            file_name.endswith('.parquet') or file_name == 'chroma.sqlite3'
            for file_name in os.listdir(self.persist_dir)
        )

    def _load_vector_db(self):
        """加载现有向量数据库"""
        self.vector_db = Chroma(
            persist_directory=self.persist_dir,
            embedding_function=self.embedder
        )
        print(f"✅ 已加载现有知识库: {self.persist_dir}")

    def build_from_directory(self, documents_dir: str = None):
        """从文档目录构建知识库"""
        documents_dir = documents_dir or "documents"

        print("🔍 加载文档...")
        loader = AdvancedDocumentLoader(documents_dir)
        raw_documents = loader.load_documents()
        print(f"📚 共加载 {len(raw_documents)} 个文档片段")

        print("✂️ 分割文档...")
        documents = self.text_splitter.split_documents(raw_documents)
        print(f"🧩 分割后得到 {len(documents)} 个文本块")

        # 创建向量数据库
        print("💾 保存到向量数据库...")
        self.vector_db = Chroma.from_documents(
            documents=documents,
            embedding=self.embedder,
            persist_directory=self.persist_dir
        )
        print(f"🎉 知识库构建完成，保存到 {self.persist_dir}")

    def search(self, query: str, k: int = 5, **kwargs) -> List[Document]:
        """检索相关文档"""
        if not self.vector_db:
            self._load_vector_db()

        return self.vector_db.similarity_search(query, k=k, **kwargs)

    def get_retriever(self, k: int = 5, **kwargs):
        """获取检索器对象"""
        if not self.vector_db:
            self._load_vector_db()

        return self.vector_db.as_retriever(
            search_kwargs={"k": k, **kwargs}
        )

    def add_documents(self, file_paths: List[str]):
        """添加新文档到知识库"""
        if not self.vector_db:
            self._load_vector_db()
        # 创建临时加载器
        loader = AdvancedDocumentLoader("")
        new_docs = []

        for path in file_paths:
            if os.path.isfile(path):
                # 临时设置目录路径为文件所在目录
                loader.directory_path = os.path.dirname(path)
                try:
                    docs = loader.load_documents([os.path.basename(path)])
                    new_docs.extend(docs)
                    print(f"✅ 成功加载: {path}")
                except Exception as e:
                    print(f"❌ 加载失败: {path} - {str(e)}")

        if not new_docs:
            return "未找到有效文档"

        # 分割文档
        split_docs = self.text_splitter.split_documents(new_docs)

        # 嵌入新文档
        texts = [doc.page_content for doc in split_docs]
        embeddings = self.embedder.embed_documents(texts)

        # 添加元数据
        for i, doc in enumerate(split_docs):
            doc.metadata['embedding'] = embeddings[i]

        # 添加到向量库
        self.vector_db.add_documents(split_docs)
        self.vector_db.persist()
        return f"✅ 成功添加 {len(split_docs)} 个新文本块"

    def delete_knowledge_base(self):
        """删除整个知识库"""
        if os.path.exists(self.persist_dir):
            import shutil
            shutil.rmtree(self.persist_dir)
            print(f"🗑️ 已删除知识库: {self.persist_dir}")
            self.vector_db = None
            return True
        return False


mcp = FastMCP(name="Travel Regulations", instructions="提供公司差旅规定查询入口")
kb = ChromaKnowledgeBase()
kb.build_from_directory()

@mcp.tool(description="提供公司差旅规定查询入口")
def travel_regulations(query: str) -> list[Document]:
    return kb.search(query)


if __name__ == "__main__":
    mcp.run(transport='sse', host="127.0.0.1", port=端口)

