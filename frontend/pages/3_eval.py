import streamlit as st
import pandas as pd
import requests
import json
import os
from datetime import datetime

EVAL_FILE = "data/history/eval_history.json"

def load_eval_history():

    if not os.path.exists(EVAL_FILE):
        return []

    with open(EVAL_FILE) as f:
        return json.load(f)
    
def records_add_value(h,m):
    new_record = {
        "query": h["query"],
        "router_accuracy": m.get("router_accuracy"),
        "retrieval_relevance": m.get("retrieval_relevance"),
        "retrieval_coverage": m.get("retrieval_coverage"),
        "faithfulness": m.get("faithfulness"),
        "answer_completeness": m.get("answer_completeness"),
        "hallucination": m.get("hallucination"),
        "overall_score": m.get("overall_score")
    }
    return new_record

st.title("📊 Evaluation Dashboard")

history = load_eval_history()

if not history:
    st.info("No evaluation data yet")
    st.stop()

records_llm = []
records_web = []
records_rag = []

for h in history:
    m = h["metrics"]
    if h["route"] == "SIMPLE":
        records_llm.append(records_add_value(h,m))
    elif h["route"] == "WEB_SEARCH":
        records_web.append(records_add_value(h,m))
    else:
        records_rag.append(records_add_value(h,m))
    
df_llm = pd.DataFrame(records_llm)
df_web = pd.DataFrame(records_web)
df_rag = pd.DataFrame(records_rag)

# ------- RAG SUM ------

st.header("RAG Answer Performance")

if len(df_rag) == 0:
    st.info("No RAG data yet")
else:
    st.subheader("Performance Summary")
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric(
        "Overall Score",
        round(df_rag["overall_score"].mean(), 2)
    )
    col2.metric(
        "Router Accuracy",
        round(df_rag["router_accuracy"].mean(), 2)
    )
    col3.metric(
        "Faithfulness",
        round(df_rag["faithfulness"].mean(), 2)
    )
    col4.metric(
        "Faithfulness",
        round(df_rag["retrieval_relevance"].mean(), 2)
    )
    col5.metric(
        "Faithfulness",
        round(df_rag["retrieval_coverage"].mean(), 2)
    )
    col6.metric(
        "Faithfulness",
        round(df_rag["answer_completeness"].mean(), 2)
    )

    st.subheader("Hallucination Risk")
    st.write(
        df_rag["hallucination"].value_counts()
    )

    st.subheader("Conversation Log")

    st.dataframe(
        df_rag
    )

# ------- WEB SUM ------

st.header("Web Answer Performance")

if len(df_web) == 0:
    st.info("No Web data yet")
else:
    st.subheader("Performance Summary")
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric(
        "Overall Score",
        round(df_web["overall_score"].mean(), 2)
    )
    col2.metric(
        "Router Accuracy",
        round(df_web["router_accuracy"].mean(), 2)
    )
    col3.metric(
        "Faithfulness",
        round(df_web["faithfulness"].mean(), 2)
    )
    col4.metric(
        "Faithfulness",
        round(df_web["retrieval_relevance"].mean(), 2)
    )
    col5.metric(
        "Faithfulness",
        round(df_web["retrieval_coverage"].mean(), 2)
    )
    col6.metric(
        "Faithfulness",
        round(df_web["answer_completeness"].mean(), 2)
    )

    st.subheader("Hallucination Risk")
    st.write(
        df_web["hallucination"].value_counts()
    )

    st.subheader("Conversation Log")

    st.dataframe(
        df_web
    )

# ------- LLM SUM ------

st.header("LLM Answer Performance")

if len(df_llm) == 0:
    st.info("No LLM data yet")
else:
    st.subheader("Performance Summary")
    col1, col2 = st.columns(2)
    col1.metric(
        "Router Accuracy",
        round(df_llm["router_accuracy"].mean(), 2)
    )
    col2.metric(
        "Faithfulness",
        round(df_llm["overall_score"].mean(), 2)
    )

    st.subheader("Conversation Log")

    st.dataframe(
        df_llm[["router_accuracy","overall_score"]]
    )