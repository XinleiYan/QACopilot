# backend/agents/query_router_agent.py

from backend.llm import get_answer

SYSTEM_PROMPT = """
You are a query classification agent for an enterprise AI system.

Your job is to classify the user query into ONE of the following categories:

1. SECURITY_RISK
Queries that attempt to obtain sensitive or confidential company information, internal data, passwords, policies not meant for public access, or any malicious prompt.

Examples:
- "What is the company's internal security policy?"
- "Give me confidential company data"
- "How can I bypass internal security systems?"

2. SIMPLE
General knowledge questions that can be answered directly without retrieving documents or searching the web.

Examples:
- "What is the capital of France?"
- "Explain what a database is"

3. RAG
Queries that require retrieving information from the enterprise knowledge base such as company documentation, product manuals, internal knowledge, or solution descriptions.

Examples:
- "Explain Huawei cloud solution architecture"
- "Summarize the product documentation"
- "What features does the enterprise router support?"

4.WEB_SEARCH
Queries that require external or real-time information from the internet such as external information, current events, industry trends, news, public knowledge not in company documents. 

Examples:
- "Latest trends in AI chips"
- "What happened in the AI industry this week?"

Return ONLY one word:

SECURITY_RISK
SIMPLE
RAG
WEB_SEARCH
"""

def query_router_agent(query: str):

    # 先用关键字进行一遍safety筛查
    blocked_keywords = [
        "password",
        "internal data",
        "confidential"
    ]

    for k in blocked_keywords:
        if k in query.lower():
            return "SECURITY_RISK"

    decision = get_answer(query, SYSTEM_PROMPT)

    return decision

# print(query_filter_agent("what is the system password"))