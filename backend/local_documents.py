import os
import re
from typing import List, Optional

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    UnstructuredExcelLoader,
    UnstructuredPowerPointLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader,
    TextLoader
)
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_core.documents import Document


class AdvancedDocumentLoader:
    def __init__(self, directory_path: str):
        self.directory_path = directory_path
        self.supported_extensions = {
            '.pdf': self._load_pdf,
            '.docx': self._load_docx,
            '.doc': self._load_docx,
            '.xlsx': self._load_excel,
            '.xls': self._load_excel,
            '.pptx': self._load_ppt,
            '.ppt': self._load_ppt,
            '.md': self._load_markdown,
            '.html': self._load_html,
            '.htm': self._load_html,
            '.txt': self._load_text,
            '.csv': self._load_csv
        }

    def load_documents(self, specific_files: Optional[List[str]] = None) -> List[Document]:
        """加载文档，可选指定特定文件"""
        all_docs = []

        if not os.path.exists(self.directory_path):
            raise FileNotFoundError(f"文档目录不存在: {self.directory_path}")

        files_to_process = []

        # 处理特定文件或整个目录
        if specific_files:
            for file_path in specific_files:
                if not os.path.isabs(file_path):
                    file_path = os.path.join(self.directory_path, file_path)
                if os.path.isfile(file_path):
                    files_to_process.append(file_path)
                else:
                    print(f"⚠️ 文件不存在: {file_path}")
        else:
            # 遍历整个目录
            for root, _, files in os.walk(self.directory_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    files_to_process.append(file_path)

        for file_path in files_to_process:
            file_ext = os.path.splitext(file_path)[1].lower()

            if file_ext in self.supported_extensions:
                try:
                    loader_func = self.supported_extensions.get(file_ext)
                    docs = loader_func(file_path)

                    # 添加文件来源信息
                    for doc in docs:
                        doc.metadata['source'] = file_path
                        doc.metadata['file_name'] = os.path.basename(file_path)

                    all_docs.extend(docs)
                    print(f"✅ 成功加载: {file_path} ({len(docs)}个片段)")

                except Exception as e:
                    print(f"❌ 加载失败: {file_path} - {str(e)}")
            else:
                print(f"⚠️ 跳过不支持的文件: {file_path}")

        return all_docs

    @staticmethod
    def _clean_text(text: str) -> str:
        """清理文本中的多余空格和特殊字符"""
        text = re.sub(r'\s+', ' ', text)  # 替换多个空格
        text = re.sub(r'\n+', '\n', text)  # 替换多个换行符
        return text.strip()

    def _load_pdf(self, file_path: str) -> List[Document]:
        """加载PDF文档"""
        loader = PyPDFLoader(file_path)
        docs = loader.load()
        for doc in docs:
            doc.page_content = self._clean_text(doc.page_content)
        return docs

    def _load_docx(self, file_path: str) -> List[Document]:
        """加载Word文档"""
        loader = Docx2txtLoader(file_path)
        docs = loader.load()
        return [Document(page_content=self._clean_text(doc.page_content)) for doc in docs]

    def _load_excel(self, file_path: str) -> List[Document]:
        """加载Excel文档"""
        loader = UnstructuredExcelLoader(file_path)
        docs = loader.load()
        return [Document(page_content=self._clean_text(doc.page_content)) for doc in docs]

    def _load_ppt(self, file_path: str) -> List[Document]:
        """加载PPT文档"""
        loader = UnstructuredPowerPointLoader(file_path)
        docs = loader.load()
        return [Document(page_content=self._clean_text(doc.page_content)) for doc in docs]

    def _load_markdown(self, file_path: str) -> List[Document]:
        """加载Markdown文档"""
        loader = UnstructuredMarkdownLoader(file_path)
        docs = loader.load()
        return [Document(page_content=self._clean_text(doc.page_content)) for doc in docs]

    def _load_html(self, file_path: str) -> List[Document]:
        """加载HTML文档"""
        loader = UnstructuredHTMLLoader(file_path)
        docs = loader.load()
        return [Document(page_content=self._clean_text(doc.page_content)) for doc in docs]

    def _load_text(self, file_path: str) -> List[Document]:
        """加载文本文件"""
        loader = TextLoader(file_path)
        docs = loader.load()
        return [Document(page_content=self._clean_text(doc.page_content)) for doc in docs]

    def _load_csv(self, file_path: str) -> List[Document]:
        """加载CSV文件"""
        loader = CSVLoader(file_path)
        docs = loader.load()
        return [Document(page_content=self._clean_text(doc.page_content)) for doc in docs]


if __name__ == '__main__':
    document_loader = AdvancedDocumentLoader("../documents")
    print(document_loader.load_documents())
