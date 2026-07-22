# 🎤 엔터테인먼트 산업 맞춤형 AI 재무 분석 대시보드 (DART-Notes-LLM)

회계/재무 지식과 AI를 결합하여, DART(전자공시시스템)의 재무제표 및 주석 데이터를 파싱하고 Google Gemini API를 활용해 엔터테인먼트사 특유의 회계 이슈(예: 전속계약권, 손상차손 등)를 자동으로 분석해주는 웹 대시보드입니다.

## ✨ 주요 기능 및 특징
- **프리미엄 금융 대시보드 UI**: 와이드 레이아웃, 사이드바, 핵심 6대 지표(매출, 영업이익, 당기순이익 등) 하이라이트 위젯, 전기 대비 증감(Delta) 및 막대 차트를 활용한 직관적인 시각화
- **정량적 재무 지표 추출**: 타겟 엔터사의 DART 고유번호를 파싱하고 주요 재무상태표/손익계산서 데이터를 원 단위에서 '억원' 단위로 가독성 있게 변환하여 표출
- **주석 텍스트 AI 정밀 분석 (Information Extraction)**: 단순히 숫자를 가져오는 것을 넘어, 비정형 '재무제표 주석(Notes)' 텍스트를 LLM(Gemini 3.5 Flash)으로 요약 및 분석
- **강력한 엣지 케이스 및 예외 처리**:
  - DART 공시 원문 특유의 깨진 마크업 태그(mismatched tag)를 방어하기 위한 `BeautifulSoup` 파싱 적용
  - 지주회사 연결재무제표만 공시되는 케이스, 사업보고서 조기/지연 공시 케이스 등 다양한 변수에 대응하는 안정적인 로직 설계

## 🛠️ 기술 스택
- **언어**: Python 3.10+
- **프레임워크**: Streamlit
- **데이터 소스**: Open DART API
- **AI 모델**: Google Gemini 3.5 Flash (`google-genai` 공식 라이브러리 사용)
- **데이터 파싱**: `beautifulsoup4`, `pandas`
- **테스트/기타**: `pytest` (TDD 기반 개발), `python-dotenv`

---

## 🚀 시작하기 (Getting Started)

### 1. API 키 발급
본 프로젝트를 실행하기 위해 두 가지 무료 API 키가 필요합니다.
* **DART API 키**: [DART 오픈 API](https://opendart.fss.or.kr/)에 회원가입 후 발급
* **Gemini API 키**: [Google AI Studio](https://aistudio.google.com/app/apikey)에서 무료 발급

### 2. 프로젝트 환경 설정
```bash
# 1. 디렉토리 이동
cd ent-dart-ai

# 2. 가상환경 생성 및 활성화
python3 -m venv venv
source venv/bin/activate  # Windows의 경우: venv\Scripts\activate

# 3. 의존성 패키지 설치
pip install -r requirements.txt
```

### 3. 환경 변수 설정
프로젝트 루트 디렉토리에 `.env` 파일을 생성하고 발급받은 API 키를 입력합니다. (`.env.example` 파일 참고)

```env
# .env 파일
DART_API_KEY=발급받은_DART_API_KEY를_여기에_입력하세요
GEMINI_API_KEY=발급받은_GEMINI_API_KEY를_여기에_입력하세요
```

### 4. 애플리케이션 실행
```bash
streamlit run app.py
```
명령어 실행 후 브라우저에서 `http://localhost:8501`로 접속하여 대시보드를 확인합니다.

---

## 🧪 테스트 실행 (Test Driven Development)
본 프로젝트는 TDD 원칙에 따라 작성되었습니다. API 호출을 모킹(Mocking)하여 과금 걱정이나 외부 네트워크 없이 로직을 검증할 수 있습니다.

```bash
# 가상환경이 활성화된 상태에서 플러그인 로드 오류를 방지하며 테스트 실행
PYTHONPATH=. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest tests/
```