# Project Overview: Automated Document Validation & Multi-Agent Report System

## 1. Requirements Analysis

### 1.1 Business & System Goal
- Goal: RAG 및 Multi-Agent 파이프라인을 활용해 긴 문서(PDF/TXT)의 정보를 자동 추출, 논리적 오류 검증, 최종 보고서 자동 생성.
- Key Value: 수작업 문서 검토의 인적 오류 방지, 검증 시간 단축, 구조화된 팩트체크 자동화.

### 1.2 Functional Requirements
1. Document Ingestion & RAG: 문서 수집, Chunking, Vector DB 기반 시맨틱 검색 환경 제공.
2. Agent A (Extraction): RAG 검색 결과를 기반으로 문서의 주요 지표 및 Fact 데이터를 JSON 스키마 형태로 추출.
3. Agent B (Validation): 추출된 JSON 데이터의 내부 모순, 누락, 규칙 위반 여부를 검증하고 Validation Log 생성.
4. Agent C (Report Generation): 검증 결과와 원본 맥락을 종합해 사용자용 Markdown 보고서 작성.
5. User Interface: 파일 업로드, 처리 과정 시각화, 최종 보고서 확인이 가능한 Streamlit Web UI 제공.

### 1.3 Non-Functional Requirements
- Hybrid Architecture: 로컬 IDE/UI 환경과 Google Colab GPU 인프라 간 ngrok 터널링 기반 통신.
- VRAM Optimization: Colab T4 GPU(16GB) 환경에 맞춘 4-bit AWQ 양자화 모델 운용.
- Strict JSON Standard: Agent 간 데이터 연동의 안정성을 위해 strict JSON 스키마 준수.

---

## 2. System Architecture & Design

### 2.1 Infrastructure & Serving Architecture
- Backend (Colab):
  - Model: Qwen/Qwen2.5-7B-Instruct-AWQ
  - Engine: vLLM (max_model_len: 4096, gpu_memory_utilization: 0.70, attention_backend: TRITON_ATTN)
  - Serving Protocol: OpenAI Compatible REST API (ngrok tunneling)
- Frontend / Client (Local):
  - Framework: LangChain, LangGraph, Streamlit
  - Vector Store: ChromaDB (Embedding: jhgan/ko-sroberta-multitask)

### 2.2 Data Pipeline Flow
- Step 1 (Document Ingestion): PDF/TXT 파일 업로드 -> Text Splitter 분할 -> Chroma VectorDB 저장
- Step 2 (Agent A: Extraction): VectorDB 검색 -> 정형 JSON 데이터 추출
- Step 3 (Agent B: Validation): Agent A의 JSON 데이터 검증 -> Validation Log 생성
- Step 4 (Agent C: Report Generation): Validation Log 수신 -> Markdown 보고서 생성
- Step 5 (UI Display): Streamlit 화면에 보고서 및 시각화 결과 출력

### 2.3 Interface Data Schema

Agent A -> Agent B (Extracted JSON Schema):
{
  "document_title": "string",
  "extracted_facts": [
    {
      "category": "string",
      "item": "string",
      "value": "string_or_number",
      "source_chunk_id": "string"
    }
  ]
}

Agent B -> Agent C (Validation Log Schema):
{
  "validation_status": "PASS_OR_FAIL_OR_WARNING",
  "issues_found": [
    {
      "rule_id": "string",
      "severity": "HIGH_OR_MID_OR_LOW",
      "description": "string",
      "evidence": "string"
    }
  ]
}

---

## 3. Development Constraints & Guidelines
- API Endpoint: 모든 LLM API 요청은 Colab ngrok 엔드포인트를 경유함 (openai_api_base="https://<your-ngrok-id>.ngrok-free.dev/v1", api_key="EMPTY").
- Inference Setting: Agent B(검증) 파이프라인의 경우 추론 일관성을 위해 Temperature를 0.0 ~ 0.2로 낮게 설정함.