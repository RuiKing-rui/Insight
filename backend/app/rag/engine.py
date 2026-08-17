'''
engine.py
├── 建知识库
│   ├── reset_knowledge_base()
│   └── process_documents()
│
└── 查知识库
    ├── get_reranker()
    ├── get_retriever()
    └── RerankRetriever
'''

import os
import shutil
from typing import Any, List, Optional
from langchain_community.document_loaders import PyPDFLoader
from langchain_core import vectorstores
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

try:
    from sentence_transformers import CrossEncoder
except ImportError:
    CrossEncoder = None


RERANKER_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
_reranker = None

# 定义存储路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "chroma_db")   # 数据库存放PDF 向量化后的 Chroma 数据
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads") # 用户上传的 PDF 存这里

#embeddings = HuggingFaceEmbeddings(model_name="moka-ai/m3e-base")
# 这里用的是阿里云的词嵌入模型，需要配置环境变量，不行的话可以用上面的
embeddings = DashScopeEmbeddings(model='text-embedding-v4')#文本转为向量的模型


#获取重排序模型，并缓存，第二次无需加载
def get_reranker():
    global _reranker
    if _reranker is not None:
        return _reranker
    if CrossEncoder is None:
        raise RuntimeError(
            "未安装 sentence-transformers，无法启用 reranking。请执行：pip install sentence-transformers"
        )
    _reranker = CrossEncoder(RERANKER_MODEL_NAME)
    return _reranker

#自定义“向量召回 + 重排序”检索器
class RerankRetriever(BaseRetriever):
    """
    两阶段检索：
    1) Chroma 向量召回 fetch_k 个候选
    2) Cross-Encoder rerank
    3) 返回 top_k
    """

    vectorstore: Any
    reranker: Any
    top_k: int = 5
    fetch_k: int = 20

    #真正执行检索
    #Document：langchain把pdf包装成为page_content+metadata，真正文本内容和来源、页码等附加信息
    def _get_relevant_documents(self, query: str) -> list[Document]:
        # 1) 先召回更多候选
        candidates: list[Document] = self.vectorstore.similarity_search(query, k=self.fetch_k)
        if not candidates:
            return []

        # 2) rerank：对 (query, doc_text) 打分
        pairs = [(query, d.page_content) for d in candidates]
        scores = self.reranker.predict(pairs)

        # 3) 按分数排序，取 top_k
        ranked = sorted(zip(candidates, scores), key=lambda x: float(x[1]), reverse=True)
        top_docs = [doc for doc, _ in ranked[: self.top_k]]

        return top_docs

#清空旧知识库（pdf以及Chroma数据），/api/upload前调用清空数据
def reset_knowledge_base():
    """
    重置知识库：
    Windows 兼容版修复：不删除 DB 文件夹（避免 WinError 32），而是清空数据。
    """

    #如果UPLOAD_DIR存在，删除整个路径，再重新mkdir
    if os.path.exists(UPLOAD_DIR):
        try:
            shutil.rmtree(UPLOAD_DIR)
        except Exception as e:
            print(f"--- [RAG] 清理上传目录警告: {e} ---")
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    #如果DB_PATH存在，删除collection中的数据，避免windows占用问题
    print("--- [RAG] 正在重置知识库数据... ---")
    try:
        if os.path.exists(DB_PATH):
            vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)
            try:
                vectorstore.delete_collection()
                print("--- [RAG] 知识库 Collection 已删除 (数据已清空) ---")
            except Exception:
                pass
    except Exception as e:
        print(f"--- [RAG] 重置数据库时遇到非致命错误 (不影响使用): {e} ---")


#PDF入库，构建知识库
def process_documents(file_paths: List[str]):
    """
    核心逻辑：读取 -> 切片 -> 向量化 -> 存储
    """
    all_splits = []
    #读取PDF存放地址下的PDF
    for file_path in file_paths:
        print(f"--- [RAG] 正在处理文档: {os.path.basename(file_path)} ---")
        try:
            #逐个读取PDF
            loader = PyPDFLoader(file_path)
            docs = loader.load()

            
            text_splitter = RecursiveCharacterTextSplitter(
                #尽量把文档切成长度约 500 的文本块
                chunk_size=500,
                #允许重叠大小为50
                chunk_overlap=50
            )
            #切成小块的更小的 Document Chunk
            splits = text_splitter.split_documents(docs)
            #将切成的chunks合并
            all_splits.extend(splits)
        except Exception as e:
            print(f"❌ 处理文件 {file_path} 失败: {e}")

    #写入Chroma，embedding嵌入
    if all_splits:
        print(f"--- [RAG] 正在将 {len(all_splits)} 个片段写入向量数据库... ---")
        Chroma.from_documents(
            documents=all_splits,
            embedding=embeddings,
            persist_directory=DB_PATH
        )
        print("--- [RAG] 写入完成 ---")
    
    return len(all_splits)

#Researcher 真正调用的入口
def get_retriever():
    """
    获取检索器：给 Agent 用的接口
    """
    if not os.path.exists(DB_PATH) or not os.listdir(DB_PATH):
        return None
    vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)
    top_k = 5
    fetch_k = 20
    reranker = get_reranker()
    return RerankRetriever(vectorstore=vectorstore, reranker=reranker, top_k=top_k, fetch_k=fetch_k)

