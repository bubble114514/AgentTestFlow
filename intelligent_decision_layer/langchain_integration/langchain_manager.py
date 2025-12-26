from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader, UnstructuredMarkdownLoader
from dotenv import load_dotenv
import os

load_dotenv()

class LangChainManager:
    """LangChain集成管理器，处理文档加载、向量存储和链管理"""
    
    def __init__(self):
        self.embeddings = DashScopeEmbeddings(
            model=os.getenv("EMBEDDING_MODEL", "text-embedding-v3")
        )
        self.vector_store = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def load_document(self, file_path: str):
        """加载不同格式的文档"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == ".txt":
            loader = TextLoader(file_path, encoding="utf-8")
        elif file_extension == ".pdf":
            loader = PyPDFLoader(file_path)
        elif file_extension in [".docx", ".doc"]:
            loader = Docx2txtLoader(file_path)
        elif file_extension in [".md", ".markdown"]:
            loader = UnstructuredMarkdownLoader(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_extension}")
        
        return loader.load()
    
    def create_vector_store(self, documents):
        """创建向量存储"""
        # 分割文档
        split_docs = self.text_splitter.split_documents(documents)
        
        # 创建向量存储
        self.vector_store = FAISS.from_documents(split_docs, self.embeddings)
        
        return self.vector_store
    
    def add_document_to_store(self, document):
        """向向量存储添加文档"""
        if not self.vector_store:
            return self.create_vector_store([document])
        
        # 分割文档
        split_docs = self.text_splitter.split_documents([document])
        
        # 添加到向量存储
        self.vector_store.add_documents(split_docs)
        
        return self.vector_store
    
    def similarity_search(self, query: str, k: int = 3):
        """相似性搜索"""
        if not self.vector_store:
            return []
        
        return self.vector_store.similarity_search(query, k=k)
    
    def save_vector_store(self, path: str):
        """保存向量存储"""
        if self.vector_store:
            self.vector_store.save_local(path)
    
    def load_vector_store(self, path: str):
        """加载向量存储"""
        self.vector_store = FAISS.load_local(path, self.embeddings)
        return self.vector_store
