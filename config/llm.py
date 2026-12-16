from config.settings import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings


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

    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL_NAME,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )