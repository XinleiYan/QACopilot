from langgraph.graph import StateGraph
import time

from backend.agents.query_router_agent import query_router_agent
from backend.agents.query_rewrite_agent import query_rewrite_agent,multi_query_expansion
from backend.agents.llm_agent import llm_agent
from backend.agents.RAG_agent import RAG_agent
from backend.agents.web_search_agent import web_search_agent
# from backend.evaluation.rag_eval import evaluate_agent
from backend.evaluation.eval_pipeline import evaluate_pipeline

# route
#  ├─ SECURITY_RISK → safety → finish
#  ├─ SIMPLE → llm → evaluation → finish
#  └─ RAG / WEB_SEARCH
#         ↓
#       rewrite
#         ├─ RAG → expand → RAG → evaluation → finish
#         └─ WEB_SEARCH → web_search → evaluation → finish

class AgentState(dict):
    query: str
    route: str
    start_time: str
    rewritten_query: str
    expanded_query:dict
    result: str
    source: str
    ref: list
    context: str
    evaluation: dict
    latency: dict
    iter_num: int

graph = StateGraph(AgentState)

def route_node(state):
    state["iter_num"] = 0
    state["start_time"] = time.time()
    state["latency"] = {}
    state["route"] = query_router_agent(state["query"])
    state["latency"]["route"] = time.time() - state["start_time"]
    return state

def safety_node(state):
    state["result"] = "Sorry, I cannot assist with requests involving sensitive or confidential information."
    state["source"] = "Guardrail"
    state["latency"]["safety"] = time.time() - state["start_time"]
    return state

def llm_node(state):
    state["result"] = llm_agent(state["query"])
    state["source"] = "LLM"
    state["latency"]["llm"] = time.time() - state["start_time"]
    return state

def rewrite_node(state):
    state["rewritten_query"] = query_rewrite_agent(state["query"], state["route"])
    state["latency"]["rewrite"] = time.time() - state["start_time"]
    return state

def web_search_node(state):
    result = web_search_agent(state["rewritten_query"])
    state["result"] = result["answer"]
    state["source"] = "Web"
    state["route"] = "WEB_SEARCH"
    state["ref"] = result["ref"]
    state["context"] = result["context"]
    state["latency"]["web"] = time.time() - state["start_time"]
    return state

def RAG_node(state):
    result = RAG_agent(state["expanded_query"])
    state["result"] = result["answer"]
    state["source"] = "RAG"
    state["route"] = "RAG"
    state["ref"] = result["ref"]
    state["context"] = result["context"]
    state["latency"]["RAG"] = time.time() - state["start_time"]
    return state

def expand_node(state):
    state["expanded_query"] = multi_query_expansion(state["query"],state["rewritten_query"])
    state["latency"]["expand"] = time.time() - state["start_time"]
    return state

def evaluation_router(state):

    score = state["evaluation"]["overall_score"]
    iter_num = state["iter_num"]
    source = state["source"]

    # 如果分数合格
    if score >= 0.6:
        return "finish"

    # 超过最大循环
    if iter_num >= 5:
        return "finish"

    # RAG 不好 → 改用 web
    if source == "RAG":
        return "web_search"

    # Web 不好 → 改用 RAG
    if source == "Web":
        return "expand"

    return "finish"

def evaluation_node(state):
    # result = evaluate_agent(state["query"],state["result"])
    result = evaluate_pipeline(state)
    state["evaluation"] = result
    state["iter_num"] += 1
    state["latency"]["evaluation"] = time.time() - state["start_time"]
    return state

graph.add_node("route", route_node)

graph.add_node("safety", safety_node)

graph.add_node("llm", llm_node)

graph.add_node("rewrite", rewrite_node)

graph.add_node("expand", expand_node)

graph.add_node("RAG", RAG_node)

graph.add_node("web_search", web_search_node)

graph.add_node("evaluation", evaluation_node)


graph.set_entry_point("route")

# graph.add_edge("rewrite", "route")

graph.add_conditional_edges(
    "route",
    lambda state: state["route"],
    {
        "SECURITY_RISK": "safety",
        "SIMPLE": "llm",
        "RAG": "rewrite",
        "WEB_SEARCH": "rewrite"
    },
)

graph.add_conditional_edges(
    "rewrite",
    lambda state: state["route"],
    {
        "RAG": "expand",
        "WEB_SEARCH": "web_search"
    },
)

graph.add_edge("expand", "RAG")

graph.add_edge("llm", "evaluation")
graph.add_edge("RAG","evaluation")
graph.add_edge("web_search", "evaluation")

# graph.set_finish_point("evaluation")
graph.add_conditional_edges(
    "evaluation",
    evaluation_router,
    {
        "web_search": "web_search",
        "expand": "expand",
        "finish": "__end__"
    }
)

agent_graph = graph.compile()