import pytest
from unittest.mock import MagicMock
from src.facade import FinancialAnalysisFacade

def test_analyze_company():
    """Test the facade logic that orchestrates DartClient and LLMAnalyzer."""
    mock_dart = MagicMock()
    mock_llm = MagicMock()
    
    mock_dart.get_corp_code.return_value = "01447264"
    mock_dart.get_financial_statements.return_value = [{"account_nm": "유동자산", "thstrm_amount": "1000000"}]
    mock_dart.search_report.return_value = "dummy_rcept_no"
    mock_dart.get_document_text.return_value = "당사의 전속계약권은 무형자산입니다."
    mock_llm.analyze_notes.return_value = "AI 분석 요약결과"
    
    facade = FinancialAnalysisFacade(dart_client=mock_dart, llm_analyzer=mock_llm)
    result = facade.analyze_company("하이브", "2023", "11011")
    
    assert result["corp_code"] == "01447264"
    assert len(result["financials"]) == 1
    assert result["analysis"] == "AI 분석 요약결과"
    
def test_analyze_company_not_found():
    """Test the facade logic when company is not found."""
    mock_dart = MagicMock()
    mock_llm = MagicMock()
    
    mock_dart.get_corp_code.return_value = None
    
    facade = FinancialAnalysisFacade(dart_client=mock_dart, llm_analyzer=mock_llm)
    result = facade.analyze_company("없는기업", "2023", "11011")
    
    assert result is None
