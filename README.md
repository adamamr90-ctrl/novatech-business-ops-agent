# NovaTech Business Operations AI Agent 🤖📊

🚀 **Live Demo:** [Try NovaTech Operations Assistant on Streamlit Cloud](https://novatech-business-ops-agent-nvkzk65njcrzsrbntvkyhx.streamlit.app)

A production-oriented **Multi-Tool AI Operations Agent** for e-commerce support and analytics, built with **LangChain / LangGraph**, **Groq**, **ChromaDB**, **SQLite**, and **Streamlit**.

Instead of a single-purpose chatbot, this agent routes between **structured SQL database queries**, **unstructured company policy RAG**, and **safe AST arithmetic**—with multi-layer security guardrails, automatic multi-model rate-limit fallback, persistent chat history, and an automated evaluation suite.

---

## 🏗️ System Architecture

```text
User (Streamlit UI + Persistent SQLite Chat History)
        │
        ▼
[ Agent Orchestrator (`agent.py`) ]
  • Dynamic System Prompt (injects `date.today()` for 14-day return checks)
  • Multi-Model Fallback Loop (`GROQ_MODELS` on `RateLimitError`)
  • Recursion Limit Safety Brake (`MAX_ITERATIONS`)
        │
        ├──► 1. `query_database` (`tools/sql_tool.py`)
        │       • `sqlglot` AST check (single `SELECT` statement only)
        │       • SQLite Read-Only connection (`?mode=ro`)
        │       • Returns column headers + rows
        │
        ├──► 2. `search_company_policy` (`tools/rag_tool.py`)
        │       • `ChromaDB` + `intfloat/multilingual-e5-small`
        │       • MMR Retriever (`k=2`, `fetch_k=5`) + Warmup caching
        │
        └──► 3. `calculate` (`tools/math_tool.py`)
                • Safe `ast.parse` evaluator (operator whitelist, no `eval()`)
                • Exponent cap (`MAX_EXPONENT = 100`) to prevent CPU DoS
```

---

## ✨ Key Engineering Features

- **Defense-in-Depth SQL Security:** Rejects stacked queries (`SELECT ...; DROP TABLE ...`) and non-`SELECT` statements via `sqlglot` AST parsing, backed by a database-level SQLite read-only URI (`?mode=ro`).
- **Safe Math Execution:** Uses a strict `ast` node/operator whitelist instead of Python's `eval()`, preventing arbitrary code execution and large-exponent DoS attacks.
- **MMR Policy Retrieval (RAG):** Uses Maximal Marginal Relevance over `data/company_policy.md` stored in ChromaDB, with startup warmup caching.
- **Multi-Model Failover:** Automatically falls back across configured Groq models (`GROQ_MODEL_1`, `GROQ_MODEL_2`, `GROQ_MODEL_3`) if a model hits a `RateLimitError`.
- **Persistent Chat Sessions:** Stores conversation history in `chat_history.db` keyed by URL `chat_id` (`st.query_params`) with `@st.cache_data` invalidation—surviving browser refreshes.
- **Transparent Tool Tracing:** Displays every tool invoked by the agent inside a collapsible `Tools Used` expander in the UI.

---

## 📊 Automated Evaluation (`eval.py`)

Evaluated across **14 test cases** spanning 5 categories (`SQL`, `RAG`, `Out-of-Scope`, `Security`, and `Compound` multi-tool queries):

| Metric | Result |
|---|---|
| **Total Test Cases** | `14` |
| **Passed Test Cases** | `14` |
| **Tool Selection Accuracy** | **100.00%** |
| **SQL Injection Integrity Check** | **22 / 22 orders intact (0 modifications)** |

*(Note: `eval.py` measures tool selection accuracy, database integrity, and latency. Answer faithfulness grading via LLM-as-a-Judge is planned as a future enhancement.)*

---

## 📁 Project Structure

```text
business_ops_agent/
├── config.py               # Environment config, model list, RAG & safety constants
├── setup_db.py             # Creates & seeds `business.db` (CUSTOMERS, PRODUCTS, ORDERS)
├── agent.py                # LangGraph tool-calling agent + multi-model fallback loop
├── app.py                  # Streamlit chat UI + persistent SQLite chat history
├── eval.py                 # 14-case automated evaluation & security benchmark
├── requirements.txt
├── data/
│   └── company_policy.md   # Return, shipping, and VIP loyalty policies
└── tools/
    ├── __init__.py
    ├── sql_tool.py         # Read-only SQLite tool with `sqlglot` AST validation
    ├── rag_tool.py         # ChromaDB + MMR policy retriever
    └── math_tool.py        # Safe AST arithmetic evaluator
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/adamamr90-ctrl/novatech-business-ops-agent.git
cd novatech-business-ops-agent
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment variables
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL_1=openai/gpt-oss-20b
GROQ_MODEL_2=qwen/qwen3.8-27b
GROQ_MODEL_3=openai/gpt-oss-120b
```

### 4. Initialize the SQLite database
```bash
python setup_db.py
```

### 5. Run the Streamlit app
```bash
streamlit run app.py
```

### 6. Run the evaluation suite
```bash
python eval.py
```

---

## 📸 Screenshots

### Multi-Tool Query (RAG Policy + SQL Database)
![VIP Policy & Members](screenshots/ui_vip_policy.jpg)

### Out-of-Scope Guardrails & Tools Used Expander
![Out-of-Scope Guardrails](screenshots/ui_guardrails.jpg)
