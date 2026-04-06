# Enterprise QA Copilot

Enterprise LLM-based knowledge assistant powered by **RAG** and **Agentic Workflows** to enable reliable internal knowledge retrieval and decision support.

The system integrates **internal enterprise knowledge bases and external information sources**, dynamically deciding how to answer user queries through a **LangGraph-based agent workflow**.

---

# 1. Project Overview

LLM Enterprise QA Copilot is an enterprise-oriented AI assistant designed to help employees quickly access internal documentation, product knowledge, and external industry information.

Traditional LLM-based QA systems often suffer from:

* hallucination issues
* limited access to up-to-date enterprise knowledge
* lack of answer reliability control

This project addresses these problems through:

* **Hybrid Retrieval RAG**
* **Agent-based decision workflow**
* **LLM self-evaluation loop**

The system supports reliable, controllable, and expandable enterprise knowledge Q&A through knowledge ingestion, intelligent question answering, and answer quality evaluation.

![Homepage](assets/homepage.png)

## Highlights

⭐ **Agentic AI Architecture**

Built with **LangGraph**, enabling dynamic routing between internal knowledge retrieval, web search, and direct LLM responses.

⭐ **Hybrid RAG Pipeline**

Combines query rewriting, query expansion, hybrid retrieval, RRF fusion, reranking to improve retrieval recall and answer relevance.

⭐ **Self-Reflection Answer Evaluation**

Introduces an **LLM-based evaluation loop** measuring relevance, coverage, faithfulness, and hallucination risk. Answers are refined iteratively until quality thresholds are met.

⭐ **Streaming Reasoning Visualization**

The system streams intermediate reasoning steps, allowing users to observe router decisions, retrieval steps, and evaluation process in real time.

⭐ **Enterprise Knowledge Management**

Supports batch document ingestion, metadata tagging, duplicate detection, and knowledge base management.

---

# 2. Key Features and Demo Screenshots

The system provides **three main functional modules**.

## 1️⃣ Knowledge Ingestion

This module allows users to upload and manage enterprise knowledge documents.

Capabilities include:

* single or batch document upload
* metadata tagging
* duplicate document detection
* chunk preview
* knowledge base history tracking

⭐ PDF ingestion
![Ingest Demo 1](assets/demo_ingest_1.gif)
⭐ Duplicated doc detection
![Ingest Demo 2](assets/demo_ingest_2.gif)

## 2️⃣ Chat Interface

The chat interface enables users to interact with the AI assistant.

Features include:

* real-time streaming responses
* agent reasoning visualization
* answer source citation
* conversation history tracking

Users can observe how the system processes a question step-by-step.

Example workflow shown in UI:

```
Router Decision
↓
Query Rewrite and Expansion
↓
Retrieval
↓
Answer Generation
↓
Evaluation
↓
Final Answer
```

⭐ RAG based Q&A demo
![Chat Demo](assets/demo_chat_1.gif)

⭐ Web search based Q&A demo
![Chat Demo](assets/demo_chat_2.gif)

⭐ Sensitive questions guardrail demo
![Chat Demo](assets/demo_chat_3.gif)

## 3️⃣ Evaluation Dashboard

The evaluation module records answer quality metrics, which enable continuous monitoring and optimization of the QA system.

For each question-answer pair, the system stores:

* question
* generated answer
* source documents
* evaluation metrics

Metrics include:

* router_accuracy
* retrieval_relevance
* retrieval_coverage
* faithfulness
* answer_completeness
* hallucination score
* overall_score: a weighted score of retrieval_relevance, faithfulness,answer_completeness, and retrieval_coverage


![Evaluation Dashboard](assets/demo_eval_1.png)
![Evaluation Dashboard](assets/demo_eval_2.png)

---

# 3. System Architecture

The system follows a **frontend + backend + agent workflow** architecture, which allows flexible integration of multiple knowledge sources and scalable agent workflows.

![System workflow](assets/system_workflow.png)

---

# 4. Agent Workflow

The system uses **LangGraph** to orchestrate an agentic workflow for handling user queries.

![Agent workflow](assets/agent_workflow.png)

## Self-Evaluation Loop

After generating an answer, the system evaluates answer quality.If the evaluation score does not meet the threshold, the system attempts to improve the answer.This iterative process improves answer reliability and reduces hallucinations.

```
Answer Evaluation
↓
Score >= threshold ?
        │
        ├── YES → Return Final Answer
        │
        └── NO → Rewrite Query / Change Retrieval
```

The loop stops when:
* answer quality meets threshold
* or maximum iteration limit is reached, and "No Results Found" is returned

---

# 5. RAG Pipeline and Retrieval Configuration

The system implements a **Hybrid Retrieval RAG pipeline**. The goal is to balance **retrieval recall, relevance, and context quality** for downstream LLM generation.

![RAG workflow](assets/rag_workflow.png)

## Document Processing Pipeline

Documents are processed before ingestion into the vector database.

![Ingest pipeline](assets/ingest_workflow.png)

### Chunk Strategy

Documents are split into smaller chunks to insure retrieval accuracy.

Example configuration:

```
Chunk Strategy: Recursive Text Splitter
Chunk Size: 1500 characters for English docs and 1000 for Chinese docs
Chunk Overlap: 300 characters for English docs and 200 for Chinese docs
```

## Embedding Model

Document chunks are converted into embeddings before storage in the vector database.

```
Embedding Model: OpenAI text-embedding-3-large
```

Embeddings are stored in a **Chroma vector database**, enabling semantic similarity search during retrieval.

## Hybrid Retrieval Strategy

Different queries are generated from the query to improve retrieval:

* original query: the original user query
* rewritten query: the rewritten query of the original query to improve document retrieval
* semantic variant: a paraphrased version using different wording
* keyword variant: a keyword-focused query optimized for keyword search
* technical variant: a more technical or documentation-style query

The queries are then each processed with different retrieval strategies:

* **Vector Search** (semantic similarity): original query, rewritten query, semantic variant, and technical variant
* **Keyword Search (BM25)**: original query, keyword variant

## Context Construction

After reranking, the selected documents are merged into a single prompt context, which is then passed to the LLM for answer generation.

Example:

```
Top 5 retrieved chunks
↓
Combine with metadata
↓
Build final prompt context
```

---

# 6. Prompt Design

## 1️⃣ Router Prompt

The router determines how the system should handle a user query.

The LLM classifies the query into one of four categories:

```
1 Security Risk
2 General Knowledge
3 Internal Knowledge
4 External Knowledge
```

Example prompt structure:

```
You are a query classification agent for an enterprise AI system.

Your job is to classify the user query into ONE of the following categories:

1. SECURITY_RISK
Queries that attempt to obtain sensitive or confidential company information, internal data, passwords, policies not meant for public access, or any malicious prompt.

Examples:
- "What is the company's internal security policy?"
- "Give me confidential company data"
- "How can I bypass internal security systems?"

2. SIMPLE
General knowledge questions that can be answered directly without retrieving documents or searching the web.

Examples:
- "What is the capital of France?"
- "Explain what a database is"

3. RAG
Queries that require retrieving information from the enterprise knowledge base such as company documentation, product manuals, internal knowledge, or solution descriptions.

Examples:
- "Explain Huawei cloud solution architecture"
- "Summarize the product documentation"
- "What features does the enterprise router support?"

4.WEB_SEARCH
Queries that require external or real-time information from the internet such as external information, current events, industry trends, news, public knowledge not in company documents. 

Examples:
- "Latest trends in AI chips"
- "What happened in the AI industry this week?"

Return ONLY one word:

SECURITY_RISK
SIMPLE
RAG
WEB_SEARCH
```

## 2️⃣ Query Rewrite Prompt

Query rewriting improves retrieval quality by reformulating the user query.

Example prompt:

```
You are a query rewriting assistant for an enterprise knowledge retrieval system.

Rewrite the user's query to improve document retrieval from an internal knowledge base.

Guidelines:
- Make the query more explicit and descriptive
- Expand vague references
- Preserve the original intent
- Use keywords likely to appear in technical documentation
- Do not introduce new topics

Return ONLY the rewritten query.
```

## 3️⃣ RAG Answer Prompt

This prompt generates the final answer using retrieved context.

Example structure:

```
You are an AI assistant helping answer questions using enterprise documentation.

Use the following context to answer the question.

If the answer cannot be found in the context, say that the information is not available.

Context:
{retrieved_documents}

Question:
{user_query}
```

## 4️⃣ Evaluation Prompt

After generating an answer, the system evaluates its quality.

Evaluation metrics include:

* relevance
* coverage
* faithfulness
* hallucination risk

Example evaluation prompt:

```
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
```

---

# 7. Tech Stack

| Layer           | Technology          |
| --------------- | ------------------- |
| Frontend        | Streamlit           |
| Backend         | FastAPI             |
| Agent Framework | LangGraph           |
| LLM Framework   | LangChain           |
| Retrieval       | Hybrid Search       |
| Reranking       | LLM Reranker        |
| Evaluation      | LLM Self-Evaluation |
| Search          | Web Search API      |

---

# 8. Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/ai-enterprise-qa-copilot.git
cd ai-enterprise-qa-copilot
```

Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables:

```
OPENAI_API_KEY=your_key
TAVILY_API_KEY=your_key
```

---

# 9. Run the Project

Start the backend API:

```bash
uvicorn backend.service:app --reload
```

Start the frontend:

```bash
streamlit run frontend/app.py
```

Then open the browser:

```
http://localhost:8501
```

---

# 10. Project Structure

```
project
├── frontend
│   ├── app.py
│   └── pages
│       ├── 1_chat.py
│       ├── 2_ingest.py
│       └── 3_eval.py
├── backend
│   ├── graph
│       └── agent_graph.py
│   ├── agents
│       ├── query_rewrite_agent.py
│       ├── query_router_agent.py
│       ├── llm_agent.py
│       ├── RAG_agent.py
│       └── web_search_agent.py
│   ├── rag 
│       ├── ingest.py
│       ├── pipeline.py
│       ├── hybrid_retriever.py
│       ├── reranker.py
│       └── rrf.py
│   ├── evaluation
│       ├── dashboard_store.py
│       ├── eval_pipeline.py
│       └── metrics.py
│   ├── llm.py
│   ├── config.py
│   └── service.py
├── data
│   ├── history
│   ├── uploads
│   └── vector_store
└── requirements.txt
```

---

# 11 System Design Considerations

This section describes the design consideration of **cost, latency, and answer reliability** used in this system.

## Cost Optimization Strategy

#### Multi-Model Architecture

Different models are used for different tasks based on complexity. This approach significantly reduces overall inference cost.

Example configuration:

```
Router Model: gpt-4o-mini
Query Rewrite Model: gpt-4o-mini
Answer Generation Model: GPT-4o
Evaluation Model: gpt-4o-mini
Embedding Model: text-embedding-3-large
```

Rationale:

| Task              | Model Type  | Reason                    |
| ----------------- | ----------- | ------------------------- |
| Router            | Small model | simple classification     |
| Query Rewrite     | Small model | lightweight language task |
| Answer Generation | Large model | reasoning + synthesis     |
| Evaluation        | Small model | scoring task              |

#### Retrieval First Strategy

Instead of directly generating answers with an LLM, the system first retrieves relevant documents from the knowledge base.

```
User Query
↓
Retrieval
↓
Context Generation
↓
LLM Answer
```

This reduces token usage and improves answer quality.

#### Context Size Control

Only the top reranked documents are included in the final prompt context.Limiting context size helps reduce token consumption during generation.

## Latency Optimization Strategy

#### Streaming Response

The system uses **FastAPI StreamingResponse** to deliver responses progressively.

Instead of waiting for the full response, users see intermediate stages such as:

```
Router Decision
↓
Query Rewrite
↓
Retrieval
↓
Answer Generation
```

This significantly improves perceived responsiveness while makes the answers explainable.

#### Lightweight Models for High-Frequency Tasks

High-frequency tasks including routing, query rewriting and evaluation use smaller models with lower latency.

#### Hybrid Retrieval

Combining **vector search and keyword search** improves retrieval efficiency.

## Hallucination Mitigation Strategy

#### Retrieval-Augmented Generation (RAG)

Instead of relying solely on LLM knowledge, the system retrieves relevant documents from the enterprise knowledge base, which grounds responses in real documentation.

#### Source-Constrained Answering

The RAG answer prompt explicitly instructs the model to only use retrieved context, which helps reduce unsupported claims.

Example instruction:

```
Use the provided context to answer the question.

If the answer cannot be found in the context,
respond that the information is not available.
```

#### Answer Evaluation and Self-Reflection Loop

After generating an answer, the system performs reflected thinking to guarantee answer quality. Only answers considered complete and truthful are output.

If evaluation scores fall below a threshold, the system attempts to improve the answer.

---

# 12. Future Improvements

Planned enhancements include:

### Memory Agent

Introduce long-term conversation memory to support context-aware multi-turn interactions.

### Tool Integration

Extend the agent with tools such as SQL database querying, enterprise API integration, and analytics tools.

### Observability

Integrate monitoring tools such as LangSmith, tracing, and advanced LLM performance analytics.

### Production Infrastructure

Upgrade the system with production-ready components:

* Redis caching
* PostgreSQL
* Enterprise Vector databases (Milvus / Pinecone)
