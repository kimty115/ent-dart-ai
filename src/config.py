import os
from dotenv import load_dotenv

def load_config():
    load_dotenv()
    
    if not os.environ.get("DART_API_KEY") or not os.environ.get("GEMINI_API_KEY"):
        raise ValueError("Missing DART_API_KEY or GEMINI_API_KEY in environment variables.")

def get_dart_api_key():
    return os.environ.get("DART_API_KEY")

def get_gemini_api_key():
    return os.environ.get("GEMINI_API_KEY")
