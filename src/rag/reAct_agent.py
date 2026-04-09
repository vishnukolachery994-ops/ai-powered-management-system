import os
import sys
import warnings
from langchain_core.prompts import ChatPromptTemplate

# Suppress Pydantic and LangChain deprecation noise
warnings.filterwarnings("ignore", category=DeprecationWarning)

# --- 🚀 MISSION-CRITICAL IMPORT BLOCK ---
# Verified bridge for LangChain 1.x / 0.3.x stability
try:
    from langchain_classic.agents import AgentExecutor, create_react_agent
except ImportError:
    try:
        from langchain.agents import AgentExecutor, create_react_agent
    except ImportError:
        # Fallback for manual environments
        from langchain.agents.agent import AgentExecutor
        from langchain.agents.react.agent import create_react_agent

try:
    from langchain import hub
except ImportError:
    import langchainhub as hub
# ---------------------------------------

from config.settings import Config
from llms.google_config import llm 
from rag.retriever_setup import get_retriever

config = Config()

def get_agent_executor(metadata_desc: str = "Uploaded Documents"):
    """
    Initializes a ReAct agent optimized for minimal LLM API calls.
    """
    # 1. Initialize local tools (FAISS Retriever)
    # Using local embeddings reduces external API reliance (Requirement 4)
    tools = [get_retriever(metadata_desc)]
    
    # 2. Prepare an Optimized ReAct Prompt
    # We use a stricter template to prevent 'looping' and save tokens/quota
    try:
        # Attempt to pull, but the local fallback below is better for 'Low-LLM' goals
        prompt = hub.pull("hwchase17/react")
    except Exception:
        prompt = ChatPromptTemplate.from_template("""
        You are a helpful assistant. Use the following tools to answer the question as concisely as possible.
        If you cannot find the answer in the tools, do not guess; state that the information is not available.

        Tools: {tools}

        Format:
        Question: {input}
        Thought: What is the most direct way to answer this?
        Action: [{tool_names}]
        Action Input: search query
        Observation: tool result
        ... (repeat Thought/Action once only if necessary)
        Thought: I have the answer.
        Final Answer: the final response

        Begin!
        Question: {input}
        Thought: {agent_scratchpad}
        """)

    # 3. Create Agent Logic
    agent = create_react_agent(llm, tools, prompt)
    
    # 4. Wrap in Executor with Strict Constraints
    return AgentExecutor(
        agent=agent,
        tools=tools,
        handle_parsing_errors=True,
        verbose=True,
        # REDUCED ITERATIONS: Limits the number of API calls per search.
        # This prevents '429 Resource Exhausted' by stopping long loops.
        max_iterations=3, 
        # Safety timeout to prevent hanging on slow network calls
        max_execution_time=25.0,
        # Ensures the agent doesn't send unnecessary 'thought' tokens back and forth
        early_stopping_method="generate"
    )

# This instance is imported by graph_builder.py
agent_executor = get_agent_executor()