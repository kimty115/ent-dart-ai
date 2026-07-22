import streamlit as st
import pandas as pd
from src.dart_client import DartClient
from src.llm_analyzer import LLMAnalyzer
from src.facade import FinancialAnalysisFacade
from src.config import load_config, get_dart_api_key, get_gemini_api_key

st.set_page_config(page_title="엔터테인먼트 AI 재무 분석", page_icon="📈", layout="wide")

def init_styles():
    st.markdown("""
        <style>
        /* 메트릭 카드 호버 효과 */
        div[data-testid="metric-container"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 5% 10%;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
            transition: all 0.2s ease-in-out;
        }
        div[data-testid="metric-container"]:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 15px rgba(0, 0, 0, 0.1);
            border-color: #3b82f6;
        }
        /* 버튼 스타일 */
        .stButton>button {
            border-radius: 8px;
            background-color: #2563eb;
            color: white;
            font-weight: bold;
            height: 3.2rem;
            transition: all 0.2s;
            border: none;
        }
        .stButton>button:hover {
            background-color: #1d4ed8;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
            color: white;
        }
        /* 메인 헤더 그라데이션 */
        .main-header {
            font-size: 2.8rem;
            font-weight: 900;
            background: -webkit-linear-gradient(45deg, #2563eb, #7c3aed);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 5px;
        }
        .sub-header {
            font-size: 1.1rem;
            color: #64748b;
            margin-bottom: 2rem;
            font-weight: 500;
        }
        </style>
    """, unsafe_allow_html=True)

def main():
    init_styles()
    
    st.markdown('<p class="main-header">📈 엔터 AI 재무 대시보드</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">DART 원시 데이터 및 Google Gemini 기반 무형자산 정밀 분석 시스템</p>', unsafe_allow_html=True)
    
    try:
        load_config()
        dart_key = get_dart_api_key()
        gemini_key = get_gemini_api_key()
    except Exception as e:
        st.error(f"설정 오류: {e}")
        return

    dart_client = DartClient(api_key=dart_key)
    llm_analyzer = LLMAnalyzer(api_key=gemini_key)
    facade = FinancialAnalysisFacade(dart_client=dart_client, llm_analyzer=llm_analyzer)

    # 사이드바로 컨트롤 이동
    with st.sidebar:
        st.markdown("## 🔍 분석 설정")
        corp_name = st.selectbox("엔터테인먼트 기업 선택", ["하이브", "에스엠", "와이지엔터테인먼트", "JYP Ent."])
        bsns_year = st.selectbox("사업연도 선택", ["2023", "2022", "2021"])
        
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_btn = st.button("🚀 AI 분석 시작", use_container_width=True)
        
        st.markdown("<br><hr>", unsafe_allow_html=True)
        st.markdown("<small style='color:#64748b'>데이터 출처: 금융감독원 DART<br>AI 엔진: Google Gemini 3.5 Flash</small>", unsafe_allow_html=True)

    if analyze_btn:
        with st.spinner(f"'{corp_name}'의 {bsns_year}년도 공시 데이터를 수집하고 AI 분석을 진행 중입니다..."):
            try:
                result = facade.analyze_company(corp_name, bsns_year, reprt_code="11011")
                
                if not result:
                    st.error("기업 고유번호를 찾을 수 없습니다. 회사명을 정확히 입력해주세요.")
                    return
                
                st.success(f"데이터 수집 및 분석이 완료되었습니다! (DART 고유번호: {result['corp_code']})")
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Layout: 2 Columns for AI Report and Key Metrics
                col1, col2 = st.columns([1, 1])
                
                # --- AI Analysis ---
                st.markdown("### 🤖 AI 주석 분석 (무형자산 및 상각 정책)")
                if result['analysis']:
                    st.info(result['analysis'], icon="✨")
                else:
                    st.info("해당 연도의 사업보고서 원문 데이터가 존재하지 않아 주석 분석 결과가 없습니다.")
                
                st.markdown("<br><hr><br>", unsafe_allow_html=True)
                
                # --- Financials ---
                st.markdown("### 📊 핵심 재무 요약")
                if result['financials']:
                    df = pd.DataFrame(result['financials'])
                    cols_to_keep = {}
                    if 'sj_nm' in df.columns: cols_to_keep['sj_nm'] = '재무제표'
                    if 'account_nm' in df.columns: cols_to_keep['account_nm'] = '계정과목'
                    if 'thstrm_amount' in df.columns: cols_to_keep['thstrm_amount'] = '당기금액'
                    if 'frmtrm_amount' in df.columns: cols_to_keep['frmtrm_amount'] = '전기금액'
                    
                    df_clean = df[list(cols_to_keep.keys())].rename(columns=cols_to_keep)
                    
                    for col in ['당기금액', '전기금액']:
                        if col in df_clean.columns:
                            df_clean[col] = pd.to_numeric(df_clean[col].str.replace(',', ''), errors='coerce') / 100000000
                    
                    key_metrics = ['자산총계', '자본총계', '부채총계', '매출액', '영업이익', '당기순이익']
                    metrics_found = []
                    for m in key_metrics:
                        row = df_clean[df_clean['계정과목'].str.contains(m, na=False)]
                        if not row.empty:
                            metrics_found.append((m, row.iloc[0]))
                            
                    chart_data = []
                    if metrics_found:
                        m_cols = st.columns(3)
                        for i, (m, row) in enumerate(metrics_found):
                            th = row['당기금액']
                            fr = row['전기금액']
                            th_val = th if pd.notnull(th) else 0
                            fr_val = fr if pd.notnull(fr) else 0
                            delta = th_val - fr_val
                            
                            with m_cols[i % 3]:
                                st.metric(
                                    label=m,
                                    value=f"{th_val:,.0f} 억원" if pd.notnull(th) else "-",
                                    delta=f"{delta:,.0f} 억원 (전기 대비)" if pd.notnull(th) and pd.notnull(fr) else None
                                )
                            chart_data.append({"계정과목": m, "당기": th_val, "전기": fr_val})
                            
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    if chart_data:
                        st.markdown("##### 📈 당기 vs 전기 비교 차트")
                        chart_df = pd.DataFrame(chart_data).set_index("계정과목")
                        st.bar_chart(chart_df, use_container_width=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("##### 📋 전체 재무제표 내역")
                    df_display = df_clean.copy()
                    for col in ['당기금액', '전기금액']:
                        if col in df_display.columns:
                            df_display[col] = df_display[col].apply(lambda x: f"{x:,.0f} 억원" if pd.notnull(x) else "-")
                            
                    st.dataframe(df_display, use_container_width=True)
                else:
                    st.info("해당 기업의 단일재무제표 데이터가 존재하지 않습니다. (연결재무제표만 공시하는 지주회사일 수 있습니다.)")
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")

if __name__ == "__main__":
    main()
