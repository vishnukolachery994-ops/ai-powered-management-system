import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.rate_limiters import InMemoryRateLimiter

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY not found. Please add it to your .env file.")

# 1. Optimized Rate Limiter
# 0.1 requests per second = 1 request every 10 seconds (6 RPM).
# This is a safe "Goldilocks" zone for the Google Free Tier to prevent 429 errors.
rate_limiter = InMemoryRateLimiter(
    requests_per_second=0.1, 
    check_every_n_seconds=0.1, 
    max_bucket_size=1 
)

# 2. LLM Initialization with Valid Model Name
# Updated model to 'gemini-2.5-flash' based on your debug report.
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    google_api_key=api_key,
    temperature=0,
    rate_limiter=rate_limiter,
    max_retries=6, # High retry count helps if you hit a brief spike
    timeout=120
)

def enhance_description_with_llm(description: str) -> str:
    """
    Requirement 3: Metadata Enhancement.
    Uses Gemini 2.5 to turn raw descriptions into structured metadata.
    """
    try:
        response = llm.invoke(f"Summarize and enhance this document description for a knowledge base: {description}")
        return response.content
    except Exception as e:
        print(f"LLM Enhancement failed: {e}")
        return description # Fallback to original if AI fails