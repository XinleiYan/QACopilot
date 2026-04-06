import json

from backend.rag.pipeline import rag_query


def RAG_agent(queries):
    answer, ref, context = rag_query(queries)

    return {
        "source": "enterprise_kb", 
        "answer": answer, 
        "ref": ref,
        "context": context
        }