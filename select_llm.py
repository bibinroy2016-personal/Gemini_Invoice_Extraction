from langchain_google_genai import ChatGoogleGenerativeAI

def select_gemini_llm(api_key: str):
    """
    Initializes the Gemini API client with the provided API key.
    """
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.1,  # Lower temperature for deterministic extraction
        google_api_key=api_key
    )
