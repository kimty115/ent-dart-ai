import streamlit as st
from src.config import load_config, get_dart_api_key, get_gemini_api_key
from src.dart_client import DartClient
from src.llm_analyzer import LLMAnalyzer
from src.facade import FinancialAnalysisFacade

# Page Config
st.set_page_config(page_title="엔터사 재무 AI 분석", layout="wide")

# Initialize configs
try:
    load_config()
except ValueError as e:
    st.error(f"환경 변수 설정 오류: {e}\n\n`.env` 파일에 API 키를 설정해주세요.")
    st.stop()

# Initialize services
@st.cache_resource
def get_facade():
    dart_client = DartClient(api_key=get_dart_api_key())
    llm_analyzer = LLMAnalyzer(api_key=get_gemini_api_key())
    return FinancialAnalysisFacade(dart_client, llm_analyzer)

facade = get_facade()

st.title("🎤 엔터테인먼트 기업 AI 재무 분석 대시보드")
st.markdown("DART API와 Gemini AI를 활용하여 재무제표와 주석(무형자산, 손상차손 등)을 분석합니다.")

col1, col2 = st.columns(2)
with col1:
    corp_name = st.selectbox("분석할 기업 선택", ["하이브", "에스엠", "JYP Ent.", "와이지엔터테인먼트"])
with col2:
    bsns_year = st.selectbox("사업연도", ["2023", "2022", "2021"])

if st.button("분석 시작", type="primary"):
    with st.spinner("DART API 데이터 수집 및 Gemini 분석 중입니다..."):
        result = facade.analyze_company(corp_name, bsns_year, reprt_code="11011")
        
        if not result:
            st.error("기업 정보를 찾을 수 없거나 데이터 수집에 실패했습니다.")
        else:
            st.success(f"분석이 완료되었습니다. (고유번호: {result['corp_code']})")
            
            st.divider()
            
            st.subheader("💡 AI 주석 분석 (전속계약권 중심)")
            if result['analysis']:
                st.info(result['analysis'])
            else:
                st.warning("주석 데이터를 가져오지 못했거나 분석 결과가 없습니다.")
                
            st.subheader("📊 주요 정량 재무 지표")
            if result['financials']:
                st.dataframe(result['financials'], use_container_width=True)
            else:
                st.warning("재무상태표/손익계산서 데이터를 가져오지 못했습니다.")
