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
        try:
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
                    import pandas as pd
                    df = pd.DataFrame(result['financials'])
                    
                    # 보기 좋은 컬럼만 필터링 및 이름 변경
                    cols_to_keep = {}
                    if 'sj_nm' in df.columns: cols_to_keep['sj_nm'] = '재무제표'
                    if 'account_nm' in df.columns: cols_to_keep['account_nm'] = '계정과목'
                    if 'thstrm_amount' in df.columns: cols_to_keep['thstrm_amount'] = '당기금액'
                    if 'frmtrm_amount' in df.columns: cols_to_keep['frmtrm_amount'] = '전기금액'
                    
                    df_clean = df[list(cols_to_keep.keys())].rename(columns=cols_to_keep)
                    
                    # 금액 데이터를 '억원' 단위로 변환
                    for col in ['당기금액', '전기금액']:
                        if col in df_clean.columns:
                            # 쉼표 제거 후 숫자로 변환
                            df_clean[col] = pd.to_numeric(df_clean[col].str.replace(',', ''), errors='coerce')
                            # 1억 단위로 나누고 포맷팅
                            df_clean[col] = (df_clean[col] / 100000000).apply(lambda x: f"{x:,.0f} 억원" if pd.notnull(x) else "-")
                            
                    st.dataframe(df_clean)
                else:
                    st.warning("재무상태표/손익계산서 데이터를 가져오지 못했습니다.")
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
