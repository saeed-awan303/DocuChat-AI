import os
from dotenv import load_dotenv

load_dotenv()

ai_model = os.getenv("GEMINI_AI_MODEL")
api_key = os.getenv("GEMINI_API_KEY")
embedding_model = os.getenv("EMBEDDING_MODEL")