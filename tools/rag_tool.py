import os
import config
from langchain_community.document_loaders import TextLoader
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.tools import tool


_vectorstore = None

def _get_vectorstore():
    global _vectorstore

    if _vectorstore is not None:
        return _vectorstore

    embedding_function = HuggingFaceEmbeddings(
            model_name=config.EMBEDDING_MODEL
        )

    if os.path.exists(config.CHROMA_DIR) and os.listdir(config.CHROMA_DIR):
        _vectorstore =  Chroma(
        persist_directory=config.CHROMA_DIR,
        embedding_function=embedding_function,
        )
    else:
        text_loader = TextLoader(config.POLICY_PATH, encoding="utf8")
        documents = text_loader.load()

        text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=config.CHUNK_SIZE,
                chunk_overlap=config.CHUNK_OVERLAP,
                length_function=len
            )

        chunks = text_splitter.split_documents(documents)
        _vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embedding_function,
            persist_directory=config.CHROMA_DIR
            )

    return _vectorstore

@tool
def search_company_policy(query: str) -> str:
    """
    Search the company's policy document and return the most relevant passages.
    Use this tool for questions about company rules, policies, and procedures.

    TOPICS COVERED
        - Return & Refund Policy
        - Shipping & Delivery Policy
        - VIP Loyalty Program

    WHEN NOT TO USE
        - Questions about specific customers, products, stock, or orders
          (e.g. "How many orders did Ahmed place?"). Use query_database instead.
        - Arithmetic or price calculations. Use calculate instead.
        - Topics not listed above, or general knowledge questions.

    HOW TO WRITE A GOOD QUERY
        - Use a clear, complete question or a descriptive phrase, e.g.
          "refund policy for returned items", not just "refund".
        - Search one topic per call. For a question that spans several
          policies, call the tool once per topic.

    IMPORTANT
        - The tool always returns the closest passages it finds, even when
          the document does not really cover the question. Read the passages
          and answer ONLY from what they say. If they do not answer the
          question, say the policy does not cover it. Do not guess.
        - Report policy details (numbers, deadlines, conditions) exactly as
          written in the passages.

    Args:
        query: A natural-language question or phrase describing the policy
               topic to look up.

    Returns:
        The most relevant policy passages as text, separated by a divider
        line, or an error message if the search fails.

    Example:
        search_company_policy("What is the return policy for damaged items?")
    """
    try:
        vectorstore = _get_vectorstore()
        retriever = vectorstore.as_retriever(
                search_type="mmr",
                search_kwargs={"k": config.K ,"fetch_k": config.FETCH_K, "lambda_mult": config.LAMBDA_MULT}
        )

        docs = retriever.invoke(query)
        if not docs:
            return "No reseaults found."
        else:
            retruned_docs = "\n\n---\n\n".join([doc.page_content for doc in docs])
            return retruned_docs
    except Exception as e:
        return f"Error: {str(e)}"

def warmup_rag():
    """Preload the embedding model and ChromaDB into memory."""
    _get_vectorstore()

