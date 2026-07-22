import pytest
from unittest.mock import patch
from src.llm_analyzer import LLMAnalyzer

def test_analyze_notes():
    """Test if LLMAnalyzer can parse the notes using the LLM mock."""
    analyzer = LLMAnalyzer(api_key="dummy_key")
    
    dummy_text = "당사의 전속계약권은 100억원이며, 당기 중 20억원의 상각을 인식했습니다."
    dummy_response = "무형자산(전속계약권): 100억원\n상각비: 20억원"
    
    # Mocking the internal API call method
    with patch.object(analyzer, '_generate_content', return_value=dummy_response):
        result = analyzer.analyze_notes(dummy_text)
        assert result is not None
        assert "무형자산" in result
        assert "100억원" in result
