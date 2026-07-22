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
                st.error("기업 고유번호를 찾을 수 없습니다. 회사명을 정확히 입력해주세요.")
            else:
                st.success(f"분석이 완료되었습니다. (고유번호: {result['corp_code']})")
                
                st.divider()
                
                st.subheader("💡 AI 주석 분석 (전속계약권 중심)")
                if result['analysis']:
                    st.info(result['analysis'])
                else:
                    st.info("해당 연도의 사업보고서 원문 데이터가 존재하지 않아 주석 분석 결과가 없습니다.")
                    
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
                    
                    # 1억 단위 수치 변환 (계산을 위해 float 형태로 유지)
                    for col in ['당기금액', '전기금액']:
                        if col in df_clean.columns:
                            df_clean[col] = pd.to_numeric(df_clean[col].str.replace(',', ''), errors='coerce') / 100000000
                    
                    st.markdown("### 💡 핵심 재무 요약")
                    key_metrics = ['자산총계', '자본총계', '부채총계', '매출액', '영업이익', '당기순이익']
                    metrics_found = []
                    
                    for m in key_metrics:
                        # 계정과목 문자열에 해당 키워드가 포함되어 있으면 추출
                        row = df_clean[df_clean['계정과목'].str.contains(m, na=False)]
                        if not row.empty:
                            metrics_found.append((m, row.iloc[0]))
                            
                    chart_data = []
                    if metrics_found:
                        # 3열 단위로 메트릭 위젯 배치
                        cols = st.columns(3)
                        for i, (m, row) in enumerate(metrics_found):
                            th = row['당기금액']
                            fr = row['전기금액']
                            th_val = th if pd.notnull(th) else 0
                            fr_val = fr if pd.notnull(fr) else 0
                            delta = th_val - fr_val
                            
                            with cols[i % 3]:
                                st.metric(
                                    label=m,
                                    value=f"{th_val:,.0f} 억원" if pd.notnull(th) else "-",
                                    delta=f"{delta:,.0f} 억원" if pd.notnull(th) and pd.notnull(fr) else None
                                )
                            chart_data.append({"계정과목": m, "당기": th_val, "전기": fr_val})
                            
                    st.markdown("---")
                    
                    if chart_data:
                        st.markdown("### 📈 당기 vs 전기 비교 차트")
                        chart_df = pd.DataFrame(chart_data).set_index("계정과목")
                        st.bar_chart(chart_df, use_container_width=True)
                        st.markdown("---")

                    st.markdown("### 📋 전체 재무제표 내역")
                    # 표로 출력할 때는 문자열 포맷팅을 적용
                    df_display = df_clean.copy()
                    for col in ['당기금액', '전기금액']:
                        if col in df_display.columns:
                            df_display[col] = df_display[col].apply(lambda x: f"{x:,.0f} 억원" if pd.notnull(x) else "-")
                            
                    st.dataframe(df_display, use_container_width=True)
                else:
                    st.info("해당 기업의 단일재무제표 데이터가 존재하지 않습니다. (연결재무제표만 공시하는 지주회사일 수 있습니다.)")
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
