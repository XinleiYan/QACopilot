import io
from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    Docx2txtLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
# from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain_chroma import Chroma

from backend.config import VECTOR_DB_PATH

import os
# os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

def ingest_doc(filepath,metadata):
    docs = parse_file(filepath)
    if docs:
        docs = clean_docs(docs)
        docs = add_metadata(docs,metadata)
        chunks = split(docs)
        print(f"total chunks:{len(chunks)}")
        embed(chunks)
        return chunks
    return False
    
# 不同格式文档识别
def parse_file(filepath):

    filepath = filepath.lower()

    if filepath.endswith(".txt"):
        loader = TextLoader(filepath, encoding="utf-8")

    elif filepath.endswith(".pdf"):
        loader = PyPDFLoader(filepath)

    elif filepath.endswith(".docx"):
        loader = Docx2txtLoader(filepath)

    elif filepath.endswith(".md"):
        loader = UnstructuredMarkdownLoader(filepath)

    elif filepath.endswith(".html") or filepath.endswith(".htm"):
        loader = UnstructuredHTMLLoader(filepath)

    else:
        return ""

    docs = loader.load()

    return docs

# 文档清洗
def clean_docs(docs):
    for doc in docs:
        doc.page_content = clean_text(doc.page_content)
    return docs

# 文档添加metadata
def add_metadata(docs, metadata):
    for i, doc in enumerate(docs):
        doc.metadata["page_id"] = i
        doc.metadata["view_url"] = metadata.get("view_url")
        doc.metadata["author"] = metadata.get("author")
        doc.metadata["tags"] = metadata.get("tags")

    return docs
# 切分
def split(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,
        chunk_overlap=300
    )
    chunks = splitter.split_documents(docs)
    return chunks

# 向量化
def embed(chunks):
    embedding = HuggingFaceEmbeddings(
        model_name="D:/software/huggingface_cache/all-MiniLM-L6-v2",
        # model_kwargs={"device": "cpu"}
    )

    vectordb = Chroma.from_documents(
        chunks,
        embedding=embedding,
        persist_directory=VECTOR_DB_PATH
    )

    vectordb.persist()

def clean_text(text):

    text = text.replace("\xa0", " ")
    text = text.replace("\u200b", "")  # zero width space
    text = text.replace("\r", "")
    
    return text.strip()

