import io
import zipfile
import requests
import xml.etree.ElementTree as ET
from typing import Optional

class DartClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def _fetch_json(self, url: str, params: dict) -> dict:
        """Fetches JSON from DART API."""
        try:
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"JSON API Error: {e}")
            return {}

    def _get_corp_codes_xml(self) -> bytes:
        """Downloads corp code ZIP from DART API and returns extracted XML bytes."""
        url = "https://opendart.fss.or.kr/api/corpCode.xml"
        response = requests.get(url, params={"crtfc_key": self.api_key}, timeout=15)
        response.raise_for_status()
        
        if response.content.startswith(b'<?xml'):
            try:
                root = ET.fromstring(response.content)
                msg = root.findtext('message', '알 수 없는 오류')
                raise ValueError(f"DART API 오류: {msg}")
            except ET.ParseError:
                raise ValueError("DART API에서 ZIP 파일이 아닌 예상치 못한 응답을 반환했습니다.")
                
        try:
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                return z.read('CORPCODE.xml')
        except zipfile.BadZipFile:
            raise ValueError("DART API 고유번호 응답이 정상적인 ZIP 파일이 아닙니다.")

    def get_corp_code(self, corp_name: str) -> Optional[str]:
        xml_data = self._get_corp_codes_xml()
        if not xml_data:
            return None
            
        try:
            root = ET.fromstring(xml_data)
            for lst in root.findall('list'):
                name_node = lst.find('corp_name')
                if name_node is not None and name_node.text == corp_name:
                    code_node = lst.find('corp_code')
                    if code_node is not None:
                        return code_node.text
            return None
        except ET.ParseError:
            return None

    def get_financial_statements(self, corp_code: str, bsns_year: str, reprt_code: str) -> Optional[list[dict]]:
        url = "https://opendart.fss.or.kr/api/fnlttSinglAcnt.json"
        params = {
            "crtfc_key": self.api_key,
            "corp_code": corp_code,
            "bsns_year": bsns_year,
            "reprt_code": reprt_code
        }
        response = self._fetch_json(url, params)
        if response:
            status = response.get("status")
            if status == "000":
                return response.get("list", [])
            elif status == "013":
                return None  # 조회된 데이터 없음
            else:
                msg = response.get("message", "알 수 없는 에러")
                raise ValueError(f"재무제표 데이터 API 오류 ({status}): {msg}")
        return None

    def search_report(self, corp_code: str, bsns_year: str, pblntf_detail_ty: str) -> Optional[str]:
        """Finds the rcept_no for a given report type"""
        url = "https://opendart.fss.or.kr/api/list.json"
        
        # DART는 최대 3개월 검색만 지원하므로, 제출 시즌인 1분기와 2분기를 나누어 검색합니다.
        search_ranges = [
            (f"{int(bsns_year)+1}0101", f"{int(bsns_year)+1}0331"),
            (f"{int(bsns_year)+1}0401", f"{int(bsns_year)+1}0630")
        ]
        
        for bgn_de, end_de in search_ranges:
            params = {
                "crtfc_key": self.api_key,
                "corp_code": corp_code,
                "bgn_de": bgn_de,
                "end_de": end_de,
                "pblntf_ty": "A",
                "pblntf_detail_ty": pblntf_detail_ty,
                "page_no": 1,
                "page_count": 10
            }
            response = self._fetch_json(url, params)
            if response:
                status = response.get("status")
                if status == "000":
                    lst = response.get("list", [])
                    if lst:
                        return lst[0].get("rcept_no")
        return None

    def _get_document_xml(self, rcept_no: str) -> bytes:
        """Downloads document ZIP from DART API and returns extracted XML bytes."""
        url = "https://opendart.fss.or.kr/api/document.xml"
        try:
            response = requests.get(url, params={"crtfc_key": self.api_key, "rcept_no": rcept_no}, timeout=15)
            response.raise_for_status()
            
            if response.content.startswith(b'<?xml'):
                root = ET.fromstring(response.content)
                msg = root.findtext('message', '알 수 없는 오류')
                raise ValueError(f"DART 문서 API 오류: {msg}")
                
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                # Find the first .xml file in the zip
                for name in z.namelist():
                    if name.endswith('.xml'):
                        return z.read(name)
            raise ValueError("ZIP 파일 내에 XML 파일이 존재하지 않습니다.")
        except requests.RequestException as e:
            raise ValueError(f"문서 원문 다운로드 실패: {e}")
        except zipfile.BadZipFile:
            raise ValueError("문서 다운로드 응답이 정상적인 ZIP 파일이 아닙니다.")

    def get_document_text(self, rcept_no: str) -> Optional[str]:
        xml_data = self._get_document_xml(rcept_no)
        if not xml_data:
            raise ValueError("추출된 XML 원본 데이터가 비어있습니다.")
            
        try:
            import warnings
            from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
            warnings.filterwarnings('ignore', category=XMLParsedAsHTMLWarning)
            
            # DART XML은 표준 규격을 벗어난 태그나 깨진 태그가 많으므로 html.parser로 유연하게 파싱합니다.
            soup = BeautifulSoup(xml_data, 'html.parser')
            text = soup.get_text(separator=' ', strip=True)
            return text[:30000]
        except Exception as e:
            raise ValueError(f"문서 파싱 실패: {e} (데이터 길이: {len(xml_data)} bytes)")
