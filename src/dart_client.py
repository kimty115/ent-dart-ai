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
        try:
            response = requests.get(url, params={"crtfc_key": self.api_key}, timeout=15)
            response.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                return z.read('CORPCODE.xml')
        except Exception as e:
            print(f"Corp Code XML Download Error: {e}")
            return b""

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
        if response and response.get("status") == "000":
            return response.get("list", [])
        return None

    def search_report(self, corp_code: str, bsns_year: str, pblntf_detail_ty: str) -> Optional[str]:
        """Finds the rcept_no for a given report type"""
        url = "https://opendart.fss.or.kr/api/list.json"
        params = {
            "crtfc_key": self.api_key,
            "corp_code": corp_code,
            "bgn_de": f"{bsns_year}0101",
            "end_de": f"{int(bsns_year)+1}0531",
            "pblntf_ty": "A",
            "pblntf_detail_ty": pblntf_detail_ty,
            "page_no": 1,
            "page_count": 10
        }
        response = self._fetch_json(url, params)
        if response and response.get("status") == "000":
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
            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                # Find the first .xml file in the zip
                for name in z.namelist():
                    if name.endswith('.xml'):
                        return z.read(name)
            return b""
        except Exception as e:
            print(f"Document XML Download Error: {e}")
            return b""

    def get_document_text(self, rcept_no: str) -> Optional[str]:
        xml_data = self._get_document_xml(rcept_no)
        if not xml_data:
            return None
            
        try:
            root = ET.fromstring(xml_data)
            # Simple text extraction for LLM parsing
            texts = []
            for elem in root.iter():
                if elem.text and elem.text.strip():
                    texts.append(elem.text.strip())
            return " ".join(texts)
        except ET.ParseError:
            return None
