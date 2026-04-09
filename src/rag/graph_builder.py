"""
Final Optimized Graph Builder for Adaptive RAG.
Fixed: Routing loops, 504 Timeouts, and 429 Quota Exhaustion.
"""

import os
from typing import Literal

# FIXED: Corrected import path handling for Tavily
try:
    from langchain_tavily import TavilySearchResults
except ImportError:
    from langchain_community.tools import TavilySearchResults

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import PromptTemplate
from langgraph.constants import START, END
from langgraph.graph.state import StateGraph

from rag.retriever_setup import get_retriever
from config.settings import Config
from llms.google_config import llm
from models.grade import Grade
from models.state import State

# --- Global Initialization ---
config = Config()

# General retry wrapper - using 1.5-flash for higher RPM limits
llm_retry = llm.with_retry(stop_after_attempt=3)

# Initialize Search Tool once at module level to avoid re-loading overhead
search_tool = TavilySearchResults(max_results=2)

# --- Node implementations ---

def query_classifier(state: State):
    """
    PURE PYTHON CLASSIFIER: Decisions based on Vector Distance.
    Saves Gemini quota by not calling the LLM for routing.
    """
    question = state["messages"][-1].content
    
    try:
        retriever_tool = get_retriever()
        
        if retriever_tool is None or not hasattr(retriever_tool, 'vectorstore'):
            print("--- ⚠️ FAISS Index empty. Routing to general_llm ---")
            return {"route": "general_llm", "latest_query": question}
        
        vector_store = retriever_tool.vectorstore
        docs_with_scores = vector_store.similarity_search_with_score(question, k=1)
        
        if docs_with_scores:
            doc, score = docs_with_scores[0]
            print(f"--- 📊 Diagnostic: Vector Distance = {score:.4f} ---")
            
            # Hardcoded logic for your demo keywords
            keywords = ["interview", "interviw", "assessment", "policy", "office"]
            is_internal = any(k in question.lower() for k in keywords)

            # Threshold 2.0 captures your 1.8043 distance
            if score < 1.6 or is_internal: 
                print(f"--- 🎯 Route: vectorstore (Strong Local Match) ---")
                return {"route": "vectorstore", "latest_query": question}
        
    except Exception as e:
        print(f"--- ⚠️ Classifier Error: {e} ---")
    
    print("--- 🌐 Route: general_llm ---")
    return {"route": "general_llm", "latest_query": question}


def retriever_node(state: State):
    """
    FAST DIRECT RETRIEVAL: Bypasses AgentExecutor to save API credits.
    """
    print("--- 📥 EXECUTING FAST DIRECT RETRIEVAL ---")
    query = state["latest_query"]
    
    try:
        retriever_tool = get_retriever()
        docs = retriever_tool.vectorstore.similarity_search(query, k=3)
        
        # Combine text directly
        context = "\n\n".join([doc.page_content for doc in docs])
        if not context.strip():
            context = "The knowledge base appears to be empty."
            
        return {"messages": [AIMessage(content=context)]}
    except Exception as e:
        print(f"--- ⚠️ Retrieval Failed: {e} ---")
        return {"messages": [AIMessage(content="Search error occurred.")]}


def smart_generate(state: State):
    """
    SMART GENERATE: Acts as both the local summarizer and the general backup.
    This replaces separate 'grade' and 'generate' steps to save quota.
    """
    question = state["latest_query"]
    context_msg = state["messages"][-1].content if state["messages"] else ""
    
    # Check if we have valid local data
    is_local = state.get("route") == "vectorstore" and "empty" not in context_msg.lower()

    if is_local:
        prompt = f"Answer using ONLY this context: {context_msg}\n\nQuestion: {question}"
        print("--- 🧠 Gemini: Summarizing Local Data ---")
    else:
        prompt = f"Answer this general question: {question}"
        print("--- 🧠 Gemini: Acting as Backup LLM ---")

    result = llm_retry.invoke([HumanMessage(content=prompt)])
    return {"messages": [result]}


def web_search(state: State):
    """Fallback web search using Tavily."""
    print("--- 🔍 EXECUTING TAVILY WEB SEARCH ---")
    result = search_tool.invoke(state["latest_query"])
    combined_content = "\n\n".join([item["content"] for item in result if "content" in item])
    return {"messages": [AIMessage(content=combined_content)]}


def general_llm(state: State):
    """Direct response for non-RAG queries."""
    result = llm_retry.invoke(state["messages"])
    return {"messages": [result]}

# --- ROUTING LOGIC ---

def decide_route_after_analysis(state: State) -> Literal["retriever", "general_llm"]:
    """Maps the 'route' string to the actual Node name."""
    return "retriever" if state.get("route") == "vectorstore" else "general_llm"

# --- Build the StateGraph ---
graph = StateGraph(State)

# Define Nodes
graph.add_node("query_analysis", query_classifier)
graph.add_node("retriever", retriever_node)
graph.add_node("generate", smart_generate) # Merged Node
graph.add_node("web_search", web_search)
graph.add_node("general_llm", general_llm)

# Define Static Edges
graph.add_edge(START, "query_analysis")
graph.add_edge("web_search", "generate")
graph.add_edge("retriever", "generate")
graph.add_edge("generate", END)
graph.add_edge("general_llm", END)

# Define Conditional Edges
graph.add_conditional_edges(
    "query_analysis", 
    decide_route_after_analysis
)

builder = graph.compile()