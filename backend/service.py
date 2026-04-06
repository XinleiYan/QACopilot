# 启动：uvicorn backend.service:app --reload

import os,json,time
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, APIRouter, Form
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.graph.agent_graph import agent_graph
from backend.rag.ingest import ingest_doc
from backend.evaluation.dashboard_store import save_eval_record

# ---------- chat接口 ----------
# class Query(BaseModel):
#     query: str

# chat_router = APIRouter(prefix="/chat")

# @chat_router.post("/")
# def chat_api(query: Query):

#     result = agent_graph.invoke(
#         {"query": query.query}
#     )

#     return {
#         "answer": result["result"]
#     }

class Query(BaseModel):
    query: str

chat_router = APIRouter(prefix="/chat")

def stream_chat(query: str):

    final_state = {}
    start_time = time.time()
    latency_map = {}

    # LangGraph streaming
    for event in agent_graph.stream({"query": query}):

        for node_name, node_output in event.items():

            # 记录最终 state
            for k, v in node_output.items():
                final_state[k] = v

            payload = {
                "stage": node_name,
                "data": node_output
            }
            latency_map[node_name] = time.time() - start_time

            yield json.dumps(payload)+"\n"

    # ---------- stream结束后做evaluation ----------

    latency = time.time() - start_time
    final_state["latency"] = latency

    # eval_result = evaluate_pipeline(final_state)

    record = {
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "answer": final_state.get("result"),
        "route": final_state.get("route"),
        "retrieved_docs": final_state.get("ref", []),
        "metrics": final_state.get("evaluation",{})
    }

    if final_state.get("route") != "SECURITY_RISK":
        save_eval_record(record)


@chat_router.post("/")
def chat_api(query: Query):

    return StreamingResponse(
        stream_chat(query.query),
        media_type="text/event-stream"
    )

# ---------- ingest接口 ----------
UPLOAD_DIR = "data/uploads"
ingest_router = APIRouter(prefix="/ingest")

@ingest_router.post("/")
async def ingest(
    file: UploadFile = File(...), 
    view_url: str = Form(None),
    author: str = Form(None),
    tags: str = Form(None)
    ):

    # 暂存上传的文件
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    metadata = {
        "view_url": view_url,
        "author": author,
        "tags": tags
    }

    chunks = ingest_doc(file_path,metadata)
    os.remove(file_path)
    if chunks:
        return {
            "filename": file.filename,
            "status": "success",
            "chunk_total": len(chunks),
            "chunks": [
                chunks[0].page_content,
                chunks[1].page_content,
                chunks[2].page_content
                ]
        }
    return {}

# batch上传
# from typing import List

# @router.post("/ingest_batch")
# async def ingest_batch(files: List[UploadFile] = File(...)):

#     results = []

#     for file in files:

#         content = await file.read()

#         text = parse_file(file.filename, content)

#         ingest_pipeline(text)

#         results.append({
#             "filename": file.filename,
#             "status": "success"
#         })

#     return {"results": results}


app = FastAPI(title="AI Copilot")

app.include_router(chat_router)
app.include_router(ingest_router)
# app.include_router(agent.router)