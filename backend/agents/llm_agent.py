from backend.llm import get_answer

SYS_PROMPT = '''
You are an assistant helping with answering general knowledge questions.
Keep the answer truthful and concise.
Return only the answer.
'''
def llm_agent(query):
    result = get_answer(query, SYS_PROMPT)
    return result