import json
import os
import sqlite3
import uuid
from contextlib import closing
import streamlit as st
import config
from agent import run_agent
from setup_db import setup_database
from tools.rag_tool import warmup_rag

DB_FILE = "chat_history.db"


@st.cache_resource
def init_db():
    """Create the chat history table and seed business.db if missing."""
    if not os.path.exists(config.DB_PATH):
        setup_database()
    with closing(sqlite3.connect(DB_FILE)) as connection, connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS chats (id TEXT PRIMARY KEY, messages TEXT)"
        )

@st.cache_resource
def init_rag():
    warmup_rag()

def run_query(sql, params=()):
    """Run one SQL statement, save the change, and return any rows."""
    with closing(sqlite3.connect(DB_FILE)) as connection, connection:
        return connection.execute(sql, params).fetchall()


@st.cache_data
def load_history(chat_id):
    """Read one chat from the database (cached until it changes)."""
    rows = run_query("SELECT messages FROM chats WHERE id = ?", (chat_id,))
    return json.loads(rows[0][0]) if rows else []


def save_history(chat_id, messages):
    run_query(
        "INSERT OR REPLACE INTO chats (id, messages) VALUES (?, ?)",
        (chat_id, json.dumps(messages, default=str)),
    )
    load_history.clear(chat_id)  # the cached copy is now out of date


def show_tools(tools_used):
    """Show the tools the agent called, if any."""
    if tools_used:
        with st.expander("Tools Used"):
            for tool in tools_used:
                st.markdown(f"- {tool}")


# 1. Page setup
st.set_page_config(page_title="NovaTech Operations Assistant", page_icon="🤖")
st.title("🤖 NovaTech Operations Assistant")
init_db()
init_rag()

# 2. Give each chat its own ID, kept in the URL so a refresh finds it again
if "chat" not in st.query_params:
    st.query_params["chat"] = uuid.uuid4().hex
chat_id = st.query_params["chat"]
messages = load_history(chat_id)

# 3. Sidebar
with st.sidebar:
    st.header("About")
    st.write("Ask a question and the agent will answer it, using its tools when needed.")

    st.subheader("Example questions")
    st.markdown(
        "- Which orders are still pending?\n"
        "- Which products are low in stock?\n"
        "- Summarize today's operations."
    )

    if st.button("Clear Chat"):
        save_history(chat_id, [])
        st.rerun()

# 4. Show previous messages
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        show_tools(message.get("tools_used"))

# 5. Handle a new question
if prompt := st.chat_input("Ask me anything..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    messages.append({"role": "user", "content": prompt})
    save_history(chat_id, messages)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                result = run_agent(prompt)

            answer = result["answer"]
            tools_used = result["tools_used"]

            st.markdown(answer)
            show_tools(tools_used)

            messages.append(
                {"role": "assistant", "content": answer, "tools_used": tools_used}
            )
            save_history(chat_id, messages)
        except Exception as error:
            st.error(f"Something went wrong: {error}")