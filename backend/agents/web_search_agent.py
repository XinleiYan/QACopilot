# from langchain_community.tools import DuckDuckGoSearchRun

# def web_search(query):

#     results = []
#     search = DuckDuckGoSearchRun()
#     results = search.run(query,max_results=5)

#     # with DDGS() as ddgs:

#     #     for r in ddgs.text(query, max_results=5):

#     #         results.append(r["body"])

#     return results

from tavily import TavilyClient
from backend.llm import get_answer
from backend.config import TAVILY_API_KEY

tavily = TavilyClient(api_key=TAVILY_API_KEY)

def web_search_agent(query):

    results = tavily.search(
        query=query,
        search_depth="advanced",
        max_results=3
    )

    context = "\n\n".join(
        [r["content"] for r in results["results"]]
    )[:4000]

    refs = [
        {
            "title": r["title"],
            "content": r["content"],
            "view_url": r["url"]
        }
        for r in results["results"]
    ]

    answer = get_answer(f"""
You are an enterprise AI assistant.

Use the web information and only the context to answer the question.
Keep the answer truthful and concise.
You can return 'No results found' if you cannot answer the quetion based on the context.

Question:
{query}

Web Context:
{context}
""")

    return {
        "source": "Web", 
        "answer": answer, 
        "ref": refs,
        "context": context
        }
