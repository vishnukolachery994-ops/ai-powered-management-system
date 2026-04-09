"""
Common tools for document and description processing.
Requirement 3: Metadata Enhancement with Rate Limiting and Error Handling.
"""

import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.rate_limiters import InMemoryRateLimiter

# 1. Configuration for Stability (Prevents 429 & 404)
# 0.1 requests per second = 1 request every 10 seconds.
rate_limiter = InMemoryRateLimiter(
    requests_per_second=0.1, 
    check_every_n_seconds=0.1, 
    max_bucket_size=1 
)

# Using gemini-2.5-flash as confirmed by your debug report
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0,
    rate_limiter=rate_limiter,
    max_retries=6,
    timeout=120
)

def enhance_description_with_llm(user_description: str) -> str:
    """
    Requirement 3: Metadata Enhancement.
    Rewrites the user description into a professional tool instruction.
    """
    prompt = f"""
    Rewrite the following user-provided document description to be used as a retriever tool instruction.
    The output must clearly state that the tool is only for answering questions about the uploaded content.

    Description: "{user_description}"

    Tool Instruction:"""

    try:
        # LLM Invoke with automatic rate limiting
        response = llm.invoke(prompt)
        return response.content.strip()
    except Exception as e:
        # Fallback Logic: Requirement 2 (Reliability)
        # If the AI hits a quota limit, we don't crash the upload.
        print(f"⚠️ LLM Enhancement fallback triggered: {e}")
        return f"Useful for answering questions about: {user_description}"