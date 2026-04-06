# from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.schema import Document

from rank_bm25 import BM25Okapi

import numpy as np
import re

from backend.config import VECTOR_DB_PATH


class HybridRetriever:

    def __init__(self):

        # embeddings = OpenAIEmbeddings()
        embedding = HuggingFaceEmbeddings(
            model_name="D:/software/huggingface_cache/all-MiniLM-L6-v2",
            # model_kwargs={"device": "cpu"}
        )

        self.vectordb = Chroma(
            persist_directory=VECTOR_DB_PATH,
            embedding_function=embedding
        )

        self.docs = self.load_documents_from_vectordb()

        self.tokenized = [self.tokenize(doc.page_content) for doc in self.docs]

        self.bm25 = BM25Okapi(self.tokenized)

    def search(self, queries, k=5):

        # vector search
        vector_results = []
        vector_queries = [
            queries["original_query"],
            queries["rewritten_query"],
            queries["semantic_variant"],
            queries["technical_variant"]
        ]
        for q in vector_queries:
            docs = self.vectordb.similarity_search(q, k)
            vector_results += docs

        # BM25 search
        bm25_results = []
        bm25_queries = [
            queries["original_query"],
            queries["keyword_variant"]
        ]
        for q in bm25_queries:
            tokenized_query = self.tokenize(q)
            bm25_scores = self.bm25.get_scores(tokenized_query)
            top_idx = np.argsort(bm25_scores)[-5:]
            bm25_docs = [self.docs[i] for i in top_idx]
            bm25_results += bm25_docs

        hybrid_docs = []

        hybrid_docs = vector_results + bm25_results

        return hybrid_docs
    
    def load_documents_from_vectordb(self):
        data = self.vectordb.get()
        documents = []
        for text,meta in zip(data["documents"],data["metadatas"]):
            documents.append(
                Document(
                    page_content=text,
                    metadata=meta
                )
            )
        return documents
    
    def tokenize(self,text):
        return re.findall(r"\w+",text.lower())