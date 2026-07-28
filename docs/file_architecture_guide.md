# DocuAgent 프로젝트 아키텍처 및 파일 구조 가이드

본 문서는 DocuAgent 시스템을 구성하는 모든 디렉터리 및 파일의 역할, 존재 목적(왜 필요한가), 그리고 각 파일이 수행하는 핵심 기능에 대한 상세 설명서입니다.

---

## 1. 프로젝트 전체 디렉터리 아키텍처

```
DocuAgent/
├── .env                        # [설정] 서버 엔드포인트 및 모델 환경 변수
├── app.py                      # [UI] Streamlit 기반 웹 애플리케이션 메인 대시보드
├── pyrightconfig.json          # [린터] Pyrefly/Pyright 정적 분석 설정 파일
├── pyrefly.json                # [린터] Pyrefly 경로 지정 설정 파일
├── docs/                       # [문서] 사양서, 프롬프트 가이드 및 아키텍처 가이드
│   ├── PROJECT_CONTEXT.md      # 프로젝트 전체 사양 및 시스템 설계서
│   ├── dev_roadmap.md          # 마일스톤별 개발 단계 로드맵
│   ├── vllm_guide.md           # vLLM GPU 서버 연동 가이드
│   ├── prompts_guide.md        # Gemini & Modern LLM 프롬프트 가이드
│   └── file_architecture_guide.md # [현재 문서] 파일별 역할 및 서술 가이드
├── modules/                    # [코어 백엔드] RAG 및 Multi-Agent 핵심 로직 모듈
│   ├── __init__.py             # 모듈 패키지 초기화 파일
│   ├── llm_client.py           # Colab vLLM 서버 연동 ChatOpenAI 인스턴스 생성을 담당
│   ├── document_processor.py   # PDF/TXT 문서 수집, Chunking 분할 처리
│   ├── vector_store.py         # ChromaDB 영속화 및 한국어 임베딩 시맨틱 검색
│   ├── agent_a.py              # Agent A: 전수 기술스펙 및 팩트 추출 정형화
│   ├── agent_b.py              # Agent B: 대금/DB스펙상충/일정모순 교차 검증
│   ├── agent_c.py              # Agent C: 오탈자 없는 Executive Report 생성
│   └── pipeline.py             # RAG 및 Agent A/B/C 통합 오케스트레이터
├── prompts/                    # [프롬프트] 에이전트별 독립 프롬프트 모듈 디렉터리
│   ├── __init__.py             # 프롬프트 패키지 통합 내보내기
│   ├── agent_a_prompt.py       # Agent A 전용 XML 프롬프트 템플릿
│   ├── agent_b_prompt.py       # Agent B 전용 XML 프롬프트 템플릿
│   ├── agent_c_prompt.py       # Agent C 전용 XML 프롬프트 템플릿
│   └── agent_prompts.py        # 레거시 하위 호환성 래퍼
└── scripts/                    # [검증 스크립트] 단체 및 통합 자동화 테스트
    ├── test_prompts.py         # 프롬프트 변수 바인딩 포맷팅 테스트
    ├── test_pipeline.py        # 통합 파이프라인 기본 테스트
    └── test_contract_validation.py # 고도화 교차 검증(DB상충/일정모순) 통합 테스트
```

---

## 2. 파일별 상세 역할 및 작성 이유

### 2.1 환경 설정 및 루트 파일

1. **`.env`**
   - **역할**: Colab ngrok vLLM 서버 주소(`VLLM_API_BASE`), API 키(`VLLM_API_KEY`), 사용할 모델명(`VLLM_MODEL`), 임베딩 모델명(`EMBEDDING_MODEL`) 등 환경 설정값을 중앙 관리합니다.
   - **필요성**: 소스 코드 내에 하드코딩 없이 서버 엔드포인트나 모델을 유연하게 변경할 수 있도록 하기 위함입니다.

2. **`app.py`**
   - **역할**: 사용자 및 평가자가 웹 브라우저에서 직접 PDF/TXT 문서를 업로드하고, 검증 진행 상황을 대시보드 형태(프로그레스 바, 팩트 표, 검증 이슈 카드, 마크다운 보고서)로 시각화하는 Streamlit 메인 프론트엔드입니다.
   - **필요성**: 복잡한 백엔드 Multi-Agent 실행 결과를 사용자가 직관적으로 확인하고 마크다운 보고서를 다운로드할 수 있는 사용자 인터페이스 제공을 위해 필요합니다.

---

### 2.2 코어 백엔드 모듈 (`modules/`)

1. **`modules/llm_client.py`**
   - **역할**: LangChain의 `ChatOpenAI` 객체를 생성하여 Colab에서 구동 중인 vLLM 서버(`Qwen2.5-7B-Instruct-AWQ`)와 통신합니다.
   - **필요성**: vLLM GPU 서버의 컨텍스트 토큰 제한(4,096 토큰)에 맞춰 `max_tokens` 및 `temperature` 추론 파라미터를 안정적으로 조절하기 위해 필요합니다.

2. **`modules/document_processor.py`**
   - **역할**: 업로드된 PDF 및 TXT 문서 확장자를 판별하여 읽어온 뒤, RAG 파이프라인에서 검색하기에 적합한 적정 길이(Chunk size: 600자)로 문단을 분할하고 출처 메타데이터를 부여합니다.
   - **필요성**: 장문의 문서를 LLM에 한 번에 입력하면 컨텍스트 길이를 초과하므로, 정교한 분할(Chunking)이 필수적입니다.

3. **`modules/vector_store.py`**
   - **역할**: 분할된 문서 Chunk를 한국어 임베딩 모델(`jhgan/ko-sroberta-multitask`)로 벡터화하여 ChromaDB 영속 저장소에 보관하고, 쿼리와 관련된 문단을 시맨틱 검색합니다.
   - **필요성**: 계약서의 방대한 내용 중 질문이나 검증 힌트와 가장 관련도가 높은 핵심 문단만을 LLM에 제공하는 RAG 기법 구현에 필수입니다.

4. **`modules/agent_a.py`**
   - **역할**: Agent A(정보 추출가) 비즈니스 로직 모듈로, RAG 검색 문맥을 받아 백엔드(Java/Python), 프론트엔드(React), DB 요구사항(본문 PostgreSQL vs 부록 MySQL) 등 전수 기술 스펙 및 대금 조건('선금', '중도금', '잔금')을 정형 JSON으로 변환합니다.
   - **필요성**: 문서 텍스트를 구조화된 JSON 데이터로 1차 정제해야 Agent B가 규칙 검증을 수행할 수 있습니다.

5. **`modules/agent_b.py`**
   - **역할**: Agent B(논리 및 교차 검사관) 모듈로, Agent A의 정형 JSON을 감사하여 `VAL-RULE-01`(대금 오차), `VAL-RULE-02`(본문 vs 부록 DB 스펙 상충), `VAL-RULE-03`(사업 기간 vs 정산일 일정 불일치)을 포착하고 `FAIL` 또는 `WARNING` 상태 로그를 출력합니다.
   - **필요성**: 문서 내에 숨겨진 치명적인 계약상 논리 모순과 수치 계산 결함을 자동으로 감지하기 위해 필요합니다.

6. **`modules/agent_c.py`**
   - **역할**: Agent C(테크니컬 라이터) 모듈로, Agent A의 팩트 데이터와 Agent B의 검증 결함 로그를 종합하여 최고경영진용 최종 Markdown 보고서를 작성합니다. 오탈자 자동 방지 핫픽스가 포함되어 있습니다.
   - **필요성**: 기술적인 JSON 결과를 경영진 및 사용자가 한눈에 파악할 수 있는 고품질 보고서 형태로 정리하기 위해 필요합니다.

7. **`modules/pipeline.py`**
   - **역할**: 문서 수집 ➔ VectorDB 저장 ➔ 시맨틱 검색 ➔ Agent A ➔ Agent B ➔ Agent C로 이어지는 전체 과정을 하나로 연결하고, 실시간 진행 상태 콜백(Progress Callback)을 제공하는 오케스트레이터입니다.
   - **필요성**: 개별 모듈들을 일관된 흐름으로 제어하고, UI 및 CLI 스크립트에서 쉽게 호출할 수 있도록 하기 위함입니다.

---

### 2.3 프롬프트 모듈 (`prompts/`)

1. **`prompts/agent_a_prompt.py`**
   - **역할**: Agent A 전용 XML 태그 기반 프롬프트 정의. 전수 기술 스펙 추출 및 원문 용어('선금', '중도금', '잔금') 보존 지침 포함.
2. **`prompts/agent_b_prompt.py`**
   - **역할**: Agent B 전용 XML 태그 기반 프롬프트 정의. 대금 오차, DB 기술 스펙 상충, 사업 일정 불일치 교차 검증 규칙 및 Few-Shot 예시 포함.
3. **`prompts/agent_c_prompt.py`**
   - **역할**: Agent C 전용 XML 태그 기반 프롬프트 정의. 오탈자 없는 Executive Report 마크다운 서식 및 조치 권고사항 가이드 명세.
4. **`prompts/__init__.py` & `prompts/agent_prompts.py`**
   - **역할**: 각 프롬프트 모듈을 통합 관리하고 레거시 코드와의 하위 호환성을 제공하는 래퍼 모듈입니다.

---

### 2.4 테스트 및 검증 스크립트 (`scripts/`)

1. **`scripts/test_contract_validation.py`**
   - **역할**: DB 기술 스펙 상충, 사업 일정 불일치, 대금 오차가 모두 포함된 실제 계약서 전문을 대상으로 통합 파이프라인을 자동 실행하고, 결함 포착 여부를 최종 검증하는 스크립트입니다.
