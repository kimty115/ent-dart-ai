import pytest
from unittest.mock import patch
from src.dart_client import DartClient

def test_get_corp_code():
    """Test if DartClient can parse corp_code from XML."""
    client = DartClient(api_key="dummy_key")
    
    dummy_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <result>
        <list>
            <corp_code>00126380</corp_code>
            <corp_name>삼성전자</corp_name>
            <stock_code>005930</stock_code>
            <modify_date>20230101</modify_date>
        </list>
        <list>
            <corp_code>01447264</corp_code>
            <corp_name>하이브</corp_name>
            <stock_code>352820</stock_code>
            <modify_date>20230101</modify_date>
        </list>
    </result>
    """
    
    with patch.object(client, '_get_corp_codes_xml', return_value=dummy_xml.encode('utf-8')):
        corp_code = client.get_corp_code("하이브")
        assert corp_code == "01447264"
        
        corp_code_not_found = client.get_corp_code("없는기업")
        assert corp_code_not_found is None

def test_get_financial_statements():
    """Test if DartClient can fetch and parse financial statements."""
    client = DartClient(api_key="dummy_key")
    
    dummy_response = {
        "status": "000",
        "message": "정상",
        "list": [
            {
                "rcept_no": "20240321001234",
                "bsns_year": "2023",
                "corp_code": "01447264",
                "sj_nm": "재무상태표",
                "account_nm": "유동자산",
                "thstrm_amount": "1000000"
            },
            {
                "rcept_no": "20240321001234",
                "bsns_year": "2023",
                "corp_code": "01447264",
                "sj_nm": "포괄손익계산서",
                "account_nm": "매출액",
                "thstrm_amount": "500000"
            }
        ]
    }
    
    with patch.object(client, '_fetch_json', return_value=dummy_response):
        data = client.get_financial_statements(corp_code="01447264", bsns_year="2023", reprt_code="11011")
        assert data is not None
        assert len(data) == 2
        assert data[0]["account_nm"] == "유동자산"
        assert data[1]["thstrm_amount"] == "500000"

def test_get_document_text():
    """Test if DartClient can fetch and parse document text from XML."""
    client = DartClient(api_key="dummy_key")
    
    dummy_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <document>
        <title>사업보고서</title>
        <body>
            <section title="3. 연결재무제표 주석">
                <text>당사의 전속계약권은 무형자산으로 계상되어 있습니다.</text>
            </section>
        </body>
    </document>
    """
    
    with patch.object(client, '_get_document_xml', return_value=dummy_xml.encode('utf-8')):
        text = client.get_document_text(rcept_no="20240321001234")
        assert text is not None
        assert "전속계약권은 무형자산으로 계상" in text
