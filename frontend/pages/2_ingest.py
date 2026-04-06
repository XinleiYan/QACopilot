import streamlit as st
import requests
import zipfile
import io
import os
import sqlite3
import pandas as pd
from datetime import datetime
import hashlib
import traceback

st.set_page_config(page_title="Document Ingestion", layout="wide")

st.title("📂 Document Ingestion")

API_URL = "http://localhost:8000/ingest"
DB_PATH = "data/history/ingest_history.db"

def file_hash(data):

    h = hashlib.sha256()
    h.update(data)

    return h.hexdigest()

def hash_exists(file_hash):

    conn = sqlite3.connect(DB_PATH)

    r = conn.execute(
        "SELECT 1 FROM history WHERE file_hash=?",
        (file_hash,)
    ).fetchone()

    conn.close()

    return r is not None

# ---------- 初始化 history 数据库 ----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        file_name TEXT,
        file_hash TEXT,
        view_url TEXT,
        author TEXT,
        tags TEXT,
        status TEXT,
        chunks INTEGER,
        time TEXT
    )
    """)
    conn.commit()
    conn.close()


def insert_history(file_name, file_hash, view_url, author, tags, status, chunks=0):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO history(file_name,file_hash, view_url,author,tags,status,chunks,time) VALUES(?,?,?,?,?,?,?,?)",
        (file_name, file_hash, view_url, author, tags, status, chunks, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()


def load_history():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM history ORDER BY id DESC", conn)
    conn.close()
    return df


init_db()

# -------- 上传方式选择 --------
mode = st.radio(
    "Select input mode",
    ["Upload Files", "Upload ZIP", "Folder Path"]
)

files_to_process = []

# -------- 1️⃣ 多文件上传 --------
if mode == "Upload Files":

    uploaded_files = st.file_uploader(
        "Upload files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:
        files_to_process = uploaded_files


# -------- 2️⃣ ZIP 上传 --------
elif mode == "Upload ZIP":

    zip_file = st.file_uploader("Upload ZIP", type=["zip"])

    if zip_file:
        with zipfile.ZipFile(zip_file) as z:
            for name in z.namelist():
                if name.endswith((".pdf", ".docx", ".txt")):
                    files_to_process.append({
                        "name": name,
                        "data": z.read(name)
                    })


# -------- 3️⃣ 本地路径 --------
elif mode == "Folder Path":

    folder_path = st.text_input("Enter local folder path")

    if folder_path and os.path.exists(folder_path):

        for root, _, files in os.walk(folder_path):
            for f in files:
                if f.endswith((".pdf", ".docx", ".txt")):
                    full_path = os.path.join(root, f)
                    files_to_process.append(full_path)


# -------- metadata 表格 --------
metadata_table = None

if files_to_process:

    st.subheader("📑 Metadata Editor")

    rows = []

    for f in files_to_process:

        if isinstance(f, str):
            name = os.path.basename(f)
        elif isinstance(f, dict):
            name = f["name"]
        else:
            name = f.name

        rows.append({
            "file_name": name,
            "view_url": "",
            "author": "",
            "tags": ""
        })

    df = pd.DataFrame(rows)

    metadata_table = st.data_editor(
        df,
        width='stretch',
        num_rows="fixed"
    )


# -------- 处理按钮 --------
if st.button("🚀 Start Ingestion"):

    if not files_to_process:
        st.warning("No valid files found")

    else:

        progress_bar = st.progress(0)
        status_box = st.empty()

        results = []

        total = len(files_to_process)

        for i, file in enumerate(files_to_process):

            meta = metadata_table.iloc[i]

            file_name = meta["file_name"]
            view_url = meta["view_url"]
            author = meta["author"]
            tags = meta["tags"]

            try:

                status_box.info(f"Processing {file_name}")

                # ---------- 不同类型处理 ----------
                if isinstance(file, str):
                    with open(file, "rb") as f:
                        files = {"file": (file_name, f)}
                        data_bytes = f.read()

                elif isinstance(file, dict):
                    files = {"file": (file_name, file["data"])}
                    data_bytes = file["data"]

                else:
                    files = {"file": (file_name, file.getvalue())}
                    data_bytes = file.getvalue()

                # ---------- 根据哈希值判断是否已解析过 ---------
                h = file_hash(data_bytes)
                if hash_exists(h):
                    st.warning(f"{file_name} already ingested")
                    insert_history(file_name, h, view_url, author, tags, "pass")
                else:
                    data = {
                                "view_url": view_url,
                                "author": author,
                                "tags": tags
                    }

                    r = requests.post(API_URL, files=files, data=data)
                    
                    r_json= r.json()

                    chunks = 0
                    if "chunks" in r_json:
                        len_chunks = r_json.get("chunk_total")
                        with st.expander(f"Preview {file_name}"):
                            for index, c in enumerate(r_json["chunks"][:5]):
                                st.markdown(f"**Chunk {index+1}**")
                                st.code(c)

                    insert_history(file_name, h, view_url, author, tags, "success", len_chunks)

                    results.append({
                        "file": file_name,
                        "status": "success"
                })

            except Exception as e:
                traceback.print_exc()
                insert_history(file_name, "", view_url, author, tags, "failed")

                results.append({
                    "file": file_name,
                    "status": "failed"
                })

                st.error(f"{file_name} error: {e}")

            progress_bar.progress((i + 1) / total)
            # percent = int((i + 1) / total * 100)
            # progress_bar.progress(percent)

        status_box.success("✅ Ingestion Completed")


# -------- ingest history --------
st.divider()

st.subheader("📊 Ingest History")

history_df = load_history()

st.dataframe(history_df, width='stretch')