개발 단계별 로드맵 (Development Roadmap)
1단계: RAG 파이프라인 구축 (기반 레이어)
1.1 로컬 개발 환경 구성

필요 패키지 설치 (langchain, langchain-openai, chromadb, sentence-transformers, pypdf, python-dotenv 등)

.env 파일에 ngrok vLLM 엔드포인트 URL 및 기본 설정값 정의

1.2 문서 로드 및 텍스트 분할 (Document Processing)

PDF / TXT 문서를 읽어오는 Loader 구현

RecursiveCharacterTextChunker 활용 (Chunk Size: 500~1000자, Overlap: 50~100자)

1.3 임베딩 및 벡터 저장소 구축 (VectorStore)

한국어 임베딩 모델 (jhgan/ko-sroberta-multitask) 로드

ChromaDB 로컬 영속화(Persistent Store) 설정 및 임베딩 저장 기능 구현

1.4 vLLM 연동 RAG 검색 체인 검증

ChatOpenAI 클래스로 Colab ngrok vLLM 서버 연동

VectorDB 시맨틱 검색 기반의 기본적인 Q&A 체인 테스트

2단계: Multi-Agent 파이프라인 구축 (핵심 로직)
2.0 프롬프트 엔지니어링 표준 수립 (Gemini & Modern LLM 최적화)

prompts.chat 사상 기반 페르소나 부여 및 Gemini XML 태그 구조화 가이드라인 명세 (docs/prompts_guide.md)

2.1 Agent A: 구조화 정보 추출 (Extraction Agent)

XML 태그 기반 RAG 문맥 프롬프트(<document_context>, <rules>, <json_schema>) 적용

지정된 JSON 스키마 규격으로 핵심 데이터 추출 구현 (JsonOutputParser 활용 및 Hallucination 방지)

2.2 Agent B: 검증 모듈 (Validation Agent)

Agent A가 넘겨준 JSON 데이터의 내부 논리 충돌 및 규칙 위반 검증 XML 프롬프트 작성

검증 추론 일관성을 위해 Temperature를 0.0~0.2로 설정 및 Severity (HIGH/MID/LOW) 분류

검증 결과 Log JSON 스키마 출력 테스트

2.3 Agent C: 보고서 생성 (Report Generation Agent)

원본 데이터 및 Agent B의 Validation Log 수신

경영진 보고용 Markdown 형태 보고서 자동 생성 XML 프롬프트 구축

2.4 Agent 오케스트레이션 (LangChain / LangGraph)

Agent A ➔ Agent B ➔ Agent C 순으로 이어지는 시퀀셜 데이터 흐름 연결 및 오류 예외 처리

3단계: 프론트엔드 인터페이스 연결 (Streamlit)
3.1 기본 UI 레이아웃 구현

파일 업로드 (PDF/TXT) 드롭존 생성

대시보드 형태의 처리 상태 및 세부 로그 영역 구성

3.2 파이프라인 통합 (Backend - Frontend 연결)

업로드된 파일의 VectorDB 저장 및 Multi-Agent 파이프라인 실행 트리거 연동

3.3 결과 출력 및 다운로드

Agent B의 검증 결과 (Pass / Warning / Fail) 상태 표시

Agent C가 생성한 최종 Markdown 보고서 렌더링 및 파일 다운로드 버튼 제공