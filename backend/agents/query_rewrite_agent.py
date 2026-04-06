# backend/agents/query_rewrite_agent.py

import json
from backend.llm import get_answer

RAG_REWRITE_PROMPT = """
You are a query rewriting assistant for an enterprise knowledge retrieval system.

Rewrite the user's query to improve document retrieval from an internal knowledge base.

Guidelines:
- Make the query more explicit and descriptive
- Expand vague references
- Preserve the original intent
- Use keywords likely to appear in technical documentation
- Do not introduce new topics

Return ONLY the rewritten query.
"""

WEB_REWRITE_PROMPT = """
You are a search query optimizer.

Rewrite the user's query so that it becomes a clear and effective web search query.

Guidelines:
- Add useful context
- Make it concise but descriptive
- Focus on keywords likely used in news or articles

Return ONLY the rewritten query.
"""

def query_rewrite_agent(query: str, route: str):

    if route == "RAG":
        prompt = RAG_REWRITE_PROMPT

    elif route == "WEB_SEARCH":
        prompt = WEB_REWRITE_PROMPT

    else:
        return query

    rewritten = get_answer(query, prompt)

    return rewritten

def multi_query_expansion(query: str, rewritten:str):

    prompt = """
You are a query expansion assistant for a RAG retrieval system. 

The user will provide a query and a rewritten clearer standalone version of the query.
The user input will be in this format:
{
    "original_query" :"",
    "rewritten_query": ""
}

Your task is to generate 5 different search queries for retrieving relevant documents.

Each query must represent a different retrieval strategy:
1. original_query: the original user query
2. rewritten_query: the provided rewritten_query
3. semantic_variant: a paraphrased version using different wording
4. keyword_variant: a keyword-focused query optimized for keyword search (BM25)
5. technical_variant: a more technical or documentation-style query

Rules:
- Preserve the original intent
- Keep queries concise
- Do not include explanations
- Output only valid JSON

Return the result in this format:

{
    "original_query": "",
    "rewritten_query": "",
    "semantic_variant": "",
    "keyword_variant": "",
    "technical_variant": ""
}

Do not output anything else.
"""
    expand_input = json.dumps({
            "original_query" : query,
            "rewritten_query": rewritten
        })

    queries = get_answer(expand_input, prompt)

    return json.loads(queries)

# def rag_retrieve(query):

#     queries = multi_query_expansion(query)

#     docs = []

#     for q in queries:

#         results = vectorstore.similarity_search(q, k=3)

#         docs.extend(results)

#     return docs