from typing import Optional, Dict, Any

class FinancialAnalysisFacade:
    def __init__(self, dart_client, llm_analyzer):
        self.dart_client = dart_client
        self.llm_analyzer = llm_analyzer

    def analyze_company(self, corp_name: str, bsns_year: str, reprt_code: str) -> Optional[Dict[str, Any]]:
        corp_code = self.dart_client.get_corp_code(corp_name)
        if not corp_code:
            return None

        financials = self.dart_client.get_financial_statements(corp_code, bsns_year, reprt_code)
        
        # 11011 = 사업보고서, DART 공시검색 API에서는 pblntf_detail_ty="A001"로 매핑됩니다.
        rcept_no = self.dart_client.search_report(corp_code, bsns_year, "A001")
        
        notes_text = None
        if rcept_no:
            notes_text = self.dart_client.get_document_text(rcept_no)
        
        analysis = None
        if notes_text:
            analysis = self.llm_analyzer.analyze_notes(notes_text)

        return {
            "corp_code": corp_code,
            "financials": financials or [],
            "analysis": analysis
        }
