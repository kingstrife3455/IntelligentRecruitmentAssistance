from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from app.core.config import settings

def get_gemini_flash():
    """The fast worker for screening, verifying, chatting, and compiling."""
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=0.2 
    )

def get_kimi_reasoning():
    """The heavy thinker for policy and coaching."""
    if not settings.MOONSHOT_API_KEY or settings.MOONSHOT_API_KEY == "dummy-moonshot-key-for-testing" or settings.MOONSHOT_API_KEY == "":
        # Fallback to Gemini if no real Moonshot key is provided to avoid crashing the demo
        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.5
        )
        
    return ChatOpenAI(
        model="kimi-k2.5", 
        api_key=settings.MOONSHOT_API_KEY, 
        base_url="https://api.moonshot.ai/v1",
        temperature=1
    )
