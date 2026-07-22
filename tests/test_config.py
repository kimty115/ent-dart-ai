import os
import pytest
from src import config

def test_load_env_variables(monkeypatch):
    """Test if config.py correctly loads required API keys from environment."""
    monkeypatch.setenv("DART_API_KEY", "mock_dart_api_key_123")
    monkeypatch.setenv("GEMINI_API_KEY", "mock_gemini_api_key_456")
    
    # Assuming config exposes a function to load/reload variables
    config.load_config()
    
    assert config.get_dart_api_key() == "mock_dart_api_key_123"
    assert config.get_gemini_api_key() == "mock_gemini_api_key_456"

def test_missing_env_variables(monkeypatch):
    """Test if config.py raises ValueError when required keys are missing."""
    monkeypatch.delenv("DART_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    
    with pytest.raises(ValueError) as excinfo:
        config.load_config()
        
    assert "DART_API_KEY" in str(excinfo.value) or "GEMINI_API_KEY" in str(excinfo.value)
