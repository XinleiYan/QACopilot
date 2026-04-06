import streamlit as st
import requests
import json

st.set_page_config(page_title="AI Copilot Chat", layout="wide")

st.title("💬 Enterprise Knowledge Copilot")

API_URL = "http://127.0.0.1:8000/chat"

# ----------version 1----------
# if "history" not in st.session_state:
#     st.session_state.history = []

# query = st.text_input("Ask your question")

# if st.button("Submit") and query:

#     try:
#         response = requests.post(
#             API_URL,
#             json={"query": query},
#             timeout=120,
#             proxies={
#                 "http": None,
#                 "https": None
#             }
#         )
#         data = response.json()

#         answer = data["answer"]

#         st.write("### Answer")
#         st.write(answer)

#         # 保存历史
#         st.session_state.history.append({
#             "q": query,
#             "a": answer
#         })
#     except Exception as e:
#         st.error(str(e))

# # 显示历史
# st.markdown("# 🕘 Chat History")

# for item in reversed(st.session_state.history):
#     st.markdown(f"**Q:** {item['q']}")
#     st.markdown(f"**A:** {item['a']}")
#     st.markdown("---")

# # --------version 2--------

# chat_col, obs_col = st.columns([3,1])

# query = st.chat_input("Ask a question")

# if query:

#     with chat_col:

#         with st.chat_message("user"):
#             st.write(query)

#         with st.chat_message("assistant"):

#             thinking_box = st.empty()
#             docs_box = st.empty()
#             answer_box = st.empty()

#             thinking_log = ""
#             answer = ""

#     with obs_col:

#         st.subheader("RAG Observability")

#         rewrite_box = st.empty()
#         retrieval_box = st.empty()
#         rerank_box = st.empty()
#         context_box = st.empty()

#     response = requests.post(
#         API_URL,
#         json={"query": query},
#         stream=True
#     )

#     for line in response.iter_lines():

#         if not line:
#             continue

#         event = json.loads(line)

#         stage = event["stage"]

#         # -------- thinking --------

#         if stage == "rewrite":

#             thinking_log += "✔ Query rewritten\n"
#             rewrite_box.code(event["rewrite_query"])

#         elif stage == "retrieval_start":
#             thinking_log += "🔍 Hybrid retrieval...\n"

#         elif stage == "retrieval_done":

#             thinking_log += "✔ Retrieval completed\n"

#             retrieval_box.write(
#                 f"Vector results: {event['vector_results']}"
#             )

#             retrieval_box.write(
#                 f"BM25 results: {event['bm25_results']}"
#             )

#         elif stage == "rerank":

#             thinking_log += "✔ Rerank done\n"

#             docs = event["top_docs"]

#             with docs_box.container():

#                 st.markdown("### Retrieved Documents")

#                 for d in docs:

#                     with st.expander(
#                         f"{d['source']} (score {d['score']})"
#                     ):
#                         st.write(d["content"])

#             rerank_box.write(docs)

#         elif stage == "context_done":

#             thinking_log += "✔ Context ready\n"

#             context_box.write(
#                 f"Context tokens: {event['context_tokens']}"
#             )

#         elif stage == "answer_start":
#             thinking_log += "🤖 Generating answer...\n"

#         thinking_box.markdown(thinking_log)

#         # -------- token streaming --------

#         if stage == "token":

#             answer += event["content"]

#             answer_box.markdown("### Answer\n\n" + answer)

# ---------version 3---------
# =========================
# session state
# =========================

if "history" not in st.session_state:
    st.session_state.history = []

if "thinking_log" not in st.session_state:
    st.session_state.thinking_log = []

if "observability" not in st.session_state:
    st.session_state.observability = {}


with st.form("query_form"):
    query = st.text_input("Ask a question", key="input_box")
    submit = st.form_submit_button("Submit")

# thinking_col, obs_col = st.columns([3, 2])

# with thinking_col:
#     thinking_container = st.container()

# with obs_col:
#     obs_container = st.container()

thinking_container = st.container()

answer_container = st.container()

history_container = st.container()


# =========================
# Streaming 调用
# =========================

if submit and query:

    response = requests.post(
        API_URL,
        json={"query": query},
        stream=True,
    )

    thinking_box = thinking_container.empty()

    answer_box = answer_container.empty()

    answer = ""
    thinking_lines = []

    msg = f"🧭 Processing user question..."
    thinking_lines.append(msg)
    thinking_box.markdown("\n\n".join(thinking_lines))

    for line in response.iter_lines():

        if not line:
            continue

        event = json.loads(line)

        stage = event["stage"]
        data = event["data"]

        # ========= Thinking 输出 =========

        if stage == "route":
            if data["route"] == "SECURITY_RISK": 
                msg = f"🚫 Guardrail question detected. Stop answering..."
            elif data["route"] == "SIMPLE":
                msg = f"🤖 Generating answer from LLM..."
            elif data["route"] == "RAG": 
                msg = "📚 Retrieving from Knowledge Base..."
            else:
                msg = "🌐 Searching Web..."

        elif stage == "llm":
            msg = f"🤖 Answer generated."
        
        elif stage == "rewrite":
            msg = f"✏️ Rewriting query...\n\nRewritten query:\n\n{data['rewritten_query']}"

        elif stage == "expand":
            msg = f"🔍 Multi-query expansion:\n\n"
            msg += f"[Original query]: {data['expanded_query']['original_query']}\n\n"
            msg += f"[Rewritten query]: {data['expanded_query']['rewritten_query']}\n\n"
            msg += f"[Semantic variant]: {data['expanded_query']['semantic_variant']}\n\n"
            msg += f"[Keyword variant]: {data['expanded_query']['keyword_variant']}\n\n"
            msg += f"[Technical variant]: {data['expanded_query']['technical_variant']}\n\n"

        elif stage == "RAG":
            msg = f"📚 Retrieved from Knowledge Base:\n\n"
            for i,r in enumerate(data['ref']):
                msg += f'[{i+1}]: ...{r["content"]}...[{r["title"].split("//")[-1]} {r["view_url"] if r["view_url"] else ""}]\n\n'
            msg += "📚 Answer generated."

        elif stage == "web_search":
            msg = f"🌐 Search results from Web:\n\n"
            for i,r in enumerate(data['ref']):
                msg += f'[{i+1}]: {r["title"].split("//")[-1]} {r["view_url"] if r["view_url"] else ""})\n\n'
            msg += f"🌐 Answer generated."

        elif stage == "evaluation":
            if data['evaluation']["overall_score"] >= 0.6:
                msg = f"📊 Evaluation of the answer: PASS"
            else:
                msg = f"📊 Evaluation of the answer: NOT PASS\n\nRetrying..."

        if msg != thinking_lines[-1]:
            thinking_lines.append(msg)
        thinking_box.markdown("\n\n".join(thinking_lines))

        # ========= Final Answer =========

        if "result" in data:

            answer = data["result"]
            source = data["source"]

            answer_box.markdown(f"{answer}\n\n[Source: {source}]")

    # ========= Thinking 可收缩 =========
    thinking_box.empty()
    with thinking_container:

        with st.expander("Thinking Process", expanded=False):

            st.markdown("\n\n".join(thinking_lines))

    # ========= 保存历史 =========

    st.session_state.history.append(
        {"query": query, "answer": answer}
    )


# =========================
# History
# =========================

with history_container:

    st.subheader("Conversation History")

    for item in reversed(st.session_state.history):

        st.markdown(f"**User:** {item['query']}")
        st.markdown(f"**Assistant:** {item['answer']}")
        st.markdown("---")