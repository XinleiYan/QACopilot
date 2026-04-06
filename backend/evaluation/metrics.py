from backend.llm import get_answer

def router_accuracy(query, route):

    prompt = f"""
Question:
{query}

Router decision:
{route}

Was this routing correct?

Answer in only CORRECT or INCORRECT
"""

    result = get_answer(prompt)

    if "CORRECT" in result:
        return 1
    else:
        return 0
    
def retrieval_relevance(query, docs):

    docs_text = "\n".join(docs[:5])

    prompt = f"""
Question:
{query}

Retrieved documents:
{docs_text}

Score relevance:

0 irrelevant
1 partially relevant
2 mostly relevant
3 highly relevant

Return number only.
"""

    score = int(get_answer(prompt))

    return score / 3

def retrieval_coverage(query, context):

    prompt = f"""
Question:
{query}

Context:
{context}

Is the context sufficient to answer the question?

Score:

0 insufficient
1 partially sufficient
2 mostly sufficient
3 fully sufficient

Return number only.
"""

    score = int(get_answer(prompt))

    return score / 3

def faithfulness_score(query, context, answer):

    prompt = f"""
Question:
{query}

Context:
{context}

Answer:
{answer}

Is the answer supported by the context?

Score:

0 contradiction
1 mostly unsupported
2 partially supported
3 fully supported

Return number only.
"""

    score = int(get_answer(prompt))

    return score / 3

def completeness_score(query, answer):

    prompt = f"""
Question:
{query}

Answer:
{answer}

Score completeness:

0 not answered
1 partial
2 mostly answered
3 fully answered

Return number only.
"""

    score = int(get_answer(prompt))

    return score / 3

def hallucination_risk(context, answer):

    prompt = f"""
Context:
{context}

Answer:
{answer}

Hallucination risk:

LOW
MEDIUM
HIGH

Return only one word
"""

    return get_answer(prompt)