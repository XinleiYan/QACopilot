import time

from backend.evaluation.metrics import router_accuracy
from backend.evaluation.metrics import retrieval_relevance
from backend.evaluation.metrics import retrieval_coverage
from backend.evaluation.metrics import faithfulness_score
from backend.evaluation.metrics import completeness_score
from backend.evaluation.metrics import hallucination_risk


def evaluate_pipeline(state):

    query = state["query"]
    answer = state["result"]

    retrieved_docs = state.get("ref", [])
    docs = []
    if retrieved_docs:
        for r in retrieved_docs:
            docs.append(r.get("content"))
    context = state.get("context", "")
    router = state.get("route")

    answer_completeness = completeness_score(query, answer)
    answer_router_accuracy = router_accuracy(query, router)
    
    evaluation = {
        "router_accuracy": answer_router_accuracy,
        "retrieval_relevance": retrieval_relevance(query, docs) if docs else "",
        "retrieval_coverage": retrieval_coverage(query, context) if context else "",
        "faithfulness": faithfulness_score(query, context, answer) if context else "",
        "answer_completeness": answer_completeness,
        "hallucination": hallucination_risk(context, answer) if context else ""
    }

    # evaluation["router_accuracy"] = router_accuracy(query, router)

    # evaluation["retrieval_relevance"] = retrieval_relevance(query, docs)

    # evaluation["retrieval_coverage"] = retrieval_coverage(query, context)

    # evaluation["faithfulness"] = faithfulness_score(query, context, answer)



    # evaluation["hallucination"] = hallucination_risk(context, answer)

    evaluation["latency"] = state.get("latency", {})

    if state["route"] in ["RAG", "WEB_SEARCH"]:
        evaluation["overall_score"] = compute_overall(evaluation)
    elif state["route"] == "safety":
        evaluation = {"overall_score": "NA"}
    else:
        evaluation = {"router_accuracy": answer_router_accuracy,"overall_score": answer_completeness}

    return evaluation


def compute_overall(e):

    overall = (
        0.25 * e["retrieval_relevance"]
        + 0.35 * e["faithfulness"]
        + 0.25 * e["answer_completeness"]
        + 0.15 * e["retrieval_coverage"]
    )

    return round(overall, 3)