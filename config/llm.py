from config.settings import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings


def get_llm():
    """create and return the gemini chat model."""

    if not settings.GEMINI_API_KEY:
        raise ValueError(
            "Gemini API key is missing. check .env file"
        )

    return ChatGoogleGenerativeAI(
        model=settings.MODEL_NAME,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0
    )

def get_embeddings():
    if not settings.GEMINI_API_KEY:
        raise ValueError("GOOGLE_API_KEY is missing. Check your .env file.")

    return GoogleGenerativeAIEmbeddings(
        model=settings.EMBEDDING_MODEL_NAME,
        google_api_key=settings.GEMINI_API_KEY
    )