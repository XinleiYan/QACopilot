from langchain_openai import ChatOpenAI
from backend.config import OPENAI_API_KEY
# from langchain.prompts import ChatPromptTemplate

def get_llm():
    llm = ChatOpenAI(
        model = "qwen3-32b",
        api_key = OPENAI_API_KEY,
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1",
        extra_body={"enable_thinking": False}
    )
    return llm

def get_answer(query,system_prompt=''):
    llm = get_llm()
    if system_prompt:
        response = llm.invoke([
            ("system", system_prompt),
            ("human", query)
        ])
    else:
        response = llm.invoke(query)

    return response.content