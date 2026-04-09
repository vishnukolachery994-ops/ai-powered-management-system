"""
Updated Retriever setup for Local Embeddings and FAISS.
Fulfills Requirement 4: Core logic implemented locally without total API reliance.
Fixed: Path consistency and explicit folder creation for persistence.
"""

import os
from langchain_core.documents import Document
from langchain_core.tools import create_retriever_tool
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# Requirement 2 & 4: Persistent storage path aligned with graph_builder/debug scripts
DB_FAISS_PATH = 'faiss_index'

# Requirement 4: Local Embedding Model (No API calls for vectorization)
# Using CPU ensures compliance with "not over-relying on external APIs"
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={'device': 'cpu'}
)

def load_local_vectorstore():
    """Helper to load the FAISS index from disk if it exists."""
    # Check for the actual index file within the folder
    if os.path.exists(os.path.join(DB_FAISS_PATH, "index.faiss")):
        try:
            return FAISS.load_local(
                DB_FAISS_PATH, 
                embeddings, 
                allow_dangerous_deserialization=True
            )
        except Exception as e:
            print(f"⚠️ Could not load existing FAISS: {e}")
    return None

def retriever_chain(chunks: list[Document]) -> bool:
    """
    Core Logic: Initialize and persist documents in FAISS.
    This creates the folder and saves the vectors to disk.
    """
    try:
        # Check for existing data to append to
        existing_vs = load_local_vectorstore()
        
        if existing_vs:
            print(f"--- ➕ Appending {len(chunks)} chunks to existing index ---")
            existing_vs.add_documents(chunks)
            vector_store = existing_vs
        else:
            print(f"--- 🏗️ Creating new index with {len(chunks)} chunks ---")
            vector_store = FAISS.from_documents(
                documents=chunks,
                embedding=embeddings
            )

        # Requirement 4: Ensure directory exists and save
        os.makedirs(DB_FAISS_PATH, exist_ok=True)
        vector_store.save_local(DB_FAISS_PATH)

        print(f"✅ SUCCESS: FAISS updated locally at '{DB_FAISS_PATH}'")
        return True
    except Exception as e:
        print(f"❌ FAISS Persistence Error: {e}")
        return False

def get_retriever(metadata_description: str = None):
    """
    Requirement 4: Semantic Search implementation.
    Returns a tool with the underlying vectorstore attached for Graph routing.
    """
    try:
        vs = load_local_vectorstore()
        
        if vs is None:
            # Fallback so the Graph doesn't crash if no files have been uploaded yet
            dummy_doc = Document(
                page_content="The knowledge base is empty. Please upload office policies.",
                metadata={"source": "system"}
            )
            vs = FAISS.from_documents([dummy_doc], embeddings)

        # k=2 to manage token limits and reduce "429 Quota" risks
        retriever = vs.as_retriever(search_kwargs={"k": 2})
        tool_desc = metadata_description or "the uploaded office policies and documents"

        # Create the LangChain StructuredTool
        retriever_tool = create_retriever_tool(
            retriever,
            "doc_retriever",
            f"Use this tool to search: {tool_desc}."
        )

        # --- 🔧 THE CRITICAL FIX ---
        # Bypasses Pydantic validation to attach the raw vectorstore 
        # This allows graph_builder.py to calculate similarity scores locally
        object.__setattr__(retriever_tool, 'vectorstore', vs)

        return retriever_tool
        
    except Exception as e:
        print(f"⚠️ Retriever Initialization Error: {e}")
        return None

# Load immediately on module import to verify index presence
load_local_vectorstore()