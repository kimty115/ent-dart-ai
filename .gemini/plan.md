# AI Financial Analysis Project Plan (TDD)

이 계획서는 `GEMINI.md`에 명시된 TDD(Test-Driven Development) 및 Tidy First 원칙에 따라 작성되었습니다. 모든 기능은 'Red(실패하는 작은 테스트 작성) -> Green(최소한의 코드로 통과) -> Refactor' 사이클을 통해 구현됩니다.

## Phase 1: Environment & Configuration
- [x] **Test:** `test_config.py` 작성. `config.py`가 환경변수(`DART_API_KEY`, `GEMINI_API_KEY`)를 정상적으로 로드하는지 확인.
- [x] **Implement:** `config.py` 작성 (python-dotenv 사용).

## Phase 2: DART API Client (`dart_client.py`)
- [x] **Test:** `DartClient.get_corp_code()` 테스트 작성. DART API의 고유번호 ZIP 응답을 모킹(Mock)하여 타겟 엔터사의 고유번호를 잘 파싱하는지 확인.
- [x] **Implement:** `DartClient.get_corp_code()` 구현.
- [x] **Test:** `DartClient.get_financial_statements()` 테스트 작성. 특정 기업의 재무제표 API 응답을 모킹하여 필요한 정량 데이터가 잘 추출되는지 확인.
- [x] **Implement:** `DartClient.get_financial_statements()` 구현.
- [x] **Test:** `DartClient.get_document_text()` 테스트 작성. 공시 원문(주석 등 비정형 텍스트)을 파싱하는 로직 테스트.
- [x] **Implement:** `DartClient.get_document_text()` 구현.

## Phase 3: AI Information Extraction (`llm_analyzer.py`)
- [x] **Test:** `LLMAnalyzer.analyze_notes()` 테스트 작성. Google Gemini API 호출을 모킹하여, 주석 텍스트가 주어졌을 때 프롬프트를 통해 예상된 형식(무형자산, 손상차손 등)의 분석 결과가 반환되는지 확인.
- [x] **Implement:** `LLMAnalyzer` 구조 및 엔터사 맞춤형 시스템 프롬프트 체이닝 구현.

## Phase 4: User Interface Integration (`app.py`)
- [x] **Test:** `app.py`에서 활용할 통합 헬퍼 함수(Facade 패턴 등) 테스트 작성.
- [x] **Implement:** Streamlit 기반의 `app.py` UI 작성 및 Phase 2, 3의 모듈 연동. (UI 자체는 주로 수동/E2E로 검증하되, 내부 로직은 모듈화하여 검증된 상태 유지)

---
*참고: 작업을 시작할 때 "go"라고 입력받으면, 위 체크리스트에서 가장 첫 번째로 완료되지 않은(Unmarked) 테스트를 먼저 작성합니다.*
