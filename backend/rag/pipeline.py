from backend.rag.hybrid_retriever import HybridRetriever
from backend.rag.rrf import reciprocal_rank_fusion
from backend.rag.reranker import Reranker
from backend.llm import get_answer


retriever = HybridRetriever()

reranker = Reranker()

def build_context(docs):

    context = ""

    for i, doc in enumerate(docs):

        context += f"\n[Document {i+1}]\n"
        context += doc.page_content + "\n"

    return context

def deduplicate_docs(docs):

    seen = set()
    unique_docs = []

    for doc in docs:

        doc_id = doc.metadata.get("id", hash(doc.page_content))

        if doc_id not in seen:
            seen.add(doc_id)
            unique_docs.append(doc)

    return unique_docs

def rag_query(queries):

    # hybrid retrieval
    docs = retriever.search(queries)

    # rrf
    fused_docs = reciprocal_rank_fusion(docs)

    # deduplicate
    dedup_docs = deduplicate_docs(fused_docs)

    # reranker
    final_docs = reranker.rerank(queries["rewritten_query"], dedup_docs)

    context = build_context(final_docs)

    prompt = f"""
You are an enterprise AI assistant.

Use the context and only the context to answer the question.
You can return 'No results found' if you cannot answer the quetion based on the context.

Context:
{context}

Question:
{queries["rewritten_query"]}
"""

    response = get_answer(prompt)

    ref = []

    for i, doc in enumerate(final_docs):
        ref.append(
            {
                "title":doc.metadata.get('source').split("\\")[-1],
                "content":doc.page_content,
                "view_url": doc.metadata.get("view_url")
            }
        )

    return response, ref, context