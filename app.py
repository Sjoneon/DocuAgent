"""
Document_Agent Streamlit Web Application
====================================
Corporate Trust Design System이 적용된 엔터프라이즈 SaaS 스타일의 지능형 문서 자동 검증 대시보드.
RAG 및 Multi-Agent 기반 전수 팩트 추출, DB/일정 교차 모순 감지 및 마크다운 보고서를 제공합니다.
(디자인 단독 미리보기용 데모 데이터 기능 포함)
"""

import os
import sys
import json
import streamlit as st  # type: ignore

# 프로젝트 루트 경로 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.pipeline import Document_Agent_Pipeline, DocuAgentPipeline

# ---------------------------------------------------------------------------
# 1. Streamlit 페이지 레이아웃 & Corporate Trust 디자인 시스템 설정
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Document_Agent - Enterprise AI Document Auditor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Corporate Trust Aesthetic System)
st.markdown("""
<style>
    /* Google Fonts: Plus Jakarta Sans */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        letter-spacing: -0.015em;
    }
    
    /* Background Base & Atmosphere */
    .main {
        background-color: #0b0f19;
        background-image: 
            radial-gradient(circle at 15% 15%, rgba(79, 70, 229, 0.12) 0%, transparent 45%),
            radial-gradient(circle at 85% 85%, rgba(124, 58, 237, 0.12) 0%, transparent 45%);
    }
    
    .stAppHeader {
        background-color: transparent;
    }
    
    /* Header Box */
    .header-container {
        position: relative;
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%);
        backdrop-filter: blur(12px);
        padding: 32px;
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 28px;
        box-shadow: 0 20px 40px -15px rgba(15, 23, 42, 0.6), 0 0 30px -5px rgba(79, 70, 229, 0.15);
    }
    
    .brand-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(79, 70, 229, 0.15);
        border: 1px solid rgba(99, 102, 241, 0.3);
        color: #818cf8;
        padding: 6px 14px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 12px;
    }
    
    .pulse-dot {
        width: 8px;
        height: 8px;
        background-color: #10b981;
        border-radius: 50%;
        box-shadow: 0 0 10px #10b981;
    }
    
    .header-title {
        background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 50%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin-bottom: 10px;
    }
    
    .header-subtitle {
        color: #94a3b8;
        font-size: 1.1rem;
        font-weight: 400;
        line-height: 1.6;
    }
    
    /* Metrics Summary Stats Bar */
    .stat-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.7) 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 20px -2px rgba(79, 70, 229, 0.08);
    }
    .stat-card:hover {
        transform: translateY(-4px);
        border-color: rgba(99, 102, 241, 0.3);
        box-shadow: 0 12px 28px -5px rgba(79, 70, 229, 0.2);
    }
    .stat-label {
        color: #94a3b8;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    .stat-value {
        color: #f8fafc;
        font-size: 1.8rem;
        font-weight: 800;
    }
    
    /* Status Badges */
    .badge-pass {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%);
        color: white;
        padding: 8px 24px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 1rem;
        box-shadow: 0 0 20px rgba(16, 185, 129, 0.35);
    }
    .badge-warning {
        background: linear-gradient(135deg, #d97706 0%, #f59e0b 100%);
        color: white;
        padding: 8px 24px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 1rem;
        box-shadow: 0 0 20px rgba(245, 158, 11, 0.35);
    }
    .badge-fail {
        background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
        color: white;
        padding: 8px 24px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 1rem;
        box-shadow: 0 0 20px rgba(239, 68, 68, 0.4);
    }
    
    /* Issue Cards */
    .issue-card-high {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(239, 68, 68, 0.4);
        border-left: 5px solid #ef4444;
        padding: 20px;
        border-radius: 14px;
        margin-bottom: 16px;
        box-shadow: 0 4px 20px -2px rgba(239, 68, 68, 0.15);
        transition: transform 0.2s ease;
    }
    .issue-card-high:hover {
        transform: translateY(-2px);
    }
    .issue-card-mid {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(245, 158, 11, 0.4);
        border-left: 5px solid #f59e0b;
        padding: 20px;
        border-radius: 14px;
        margin-bottom: 16px;
        box-shadow: 0 4px 20px -2px rgba(245, 158, 11, 0.15);
    }
    .evidence-box {
        background: rgba(15, 23, 42, 0.6);
        border-radius: 8px;
        padding: 10px 14px;
        margin-top: 10px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        font-family: monospace;
        font-size: 0.88rem;
        color: #cbd5e1;
    }
    
    /* Primary Action Buttons Override */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 20px 0 rgba(79, 70, 229, 0.35) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px 0 rgba(79, 70, 229, 0.5) !important;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        height: 48px;
        border-radius: 12px;
        padding: 0 24px;
        background-color: rgba(30, 41, 59, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.05);
        color: #94a3b8;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.2) 0%, rgba(124, 58, 237, 0.2) 100%) !important;
        border-color: rgba(99, 102, 241, 0.4) !important;
        color: #f8fafc !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 2. 세션 상태(Session State) 변수 초기화
# ---------------------------------------------------------------------------
if "pipeline_results" not in st.session_state:
    st.session_state.pipeline_results = None
if "uploaded_file_path" not in st.session_state:
    st.session_state.uploaded_file_path = None

# ---------------------------------------------------------------------------
# 3. Header Container Render
# ---------------------------------------------------------------------------
st.markdown("""
<div class="header-container">
    <div class="brand-badge">
        <div class="pulse-dot"></div> Corporate Trust AI Engine Connected
    </div>
    <div class="header-title">🛡️ Document_Agent : 지능형 문서 자동 검증 플랫폼</div>
    <div class="header-subtitle">RAG 시맨틱 검색 & Multi-Agent 기반 전수 팩트 추출 · DB 요구사항/일정 교차 모순 감지 · 경영진 보고서 자동 생성</div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 4. Sidebar (Enterprise Configuration Panel & Demo Preview)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/isometric/100/document.png", width=65)
    st.title("⚙️ 시스템 설정")
    
    # vLLM Server Live Status Indicator
    ngrok_url = os.getenv("VLLM_API_BASE", "https://bobbed-friend-jacket.ngrok-free.dev/v1")
    st.markdown(f"""
    <div style="background: rgba(30, 41, 59, 0.6); padding: 14px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.08); margin-bottom: 16px;">
        <div style="font-size: 0.8rem; color: #94a3b8; font-weight: 600; text-transform: uppercase;">vLLM Backend Engine</div>
        <div style="font-size: 0.95rem; color: #f8fafc; font-weight: 700; margin-top: 4px;">Qwen2.5-7B-Instruct-AWQ</div>
        <div style="font-size: 0.78rem; color: #818cf8; word-break: break-all; margin-top: 6px;">{ngrok_url}</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()

    # 🎨 디자인 단독 체크용 데모 버튼 추가
    st.subheader("🎨 디자인 전용 미리보기")
    if st.button("✨ 데모 데이터로 디자인 미리보기", use_container_width=True):
        st.session_state.uploaded_file_path = "Document_Agent_Contract_Sample.pdf"
        st.session_state.pipeline_results = {
            "agent_a_output": {
                "document_title": "Document_Agent 차세대 시스템 구축용역 표준 계약서",
                "extracted_facts": [
                    {"category": "Financial", "item": "총 계약 금액", "value": "150,000,000 원", "source_chunk_id": "[제1조 2.]"},
                    {"category": "Financial", "item": "선금", "value": "45,000,000 원 (30%)", "source_chunk_id": "[제2조 1.]"},
                    {"category": "Financial", "item": "중도금", "value": "60,000,000 원 (40%)", "source_chunk_id": "[제2조 2.]"},
                    {"category": "Financial", "item": "잔금", "value": "60,000,000 원 (40%)", "source_chunk_id": "[제2조 3.]"},
                    {"category": "Technical_Spec", "item": "개발 환경 (프레임워크 및 인프라)", "value": "Backend: Java 21, Spring Boot 3.x, Frontend: React 19, Docker 및 Kubernetes", "source_chunk_id": "[제4조 4.1]"},
                    {"category": "Technical_Spec", "item": "데이터베이스 엔진", "value": "PostgreSQL 15 이상 버전", "source_chunk_id": "[제4조 4.2]"},
                    {"category": "Technical_Spec", "item": "데이터베이스 요구사항", "value": "MySQL 8.0 (InnoDB 엔진)", "source_chunk_id": "[부록 2]"},
                    {"category": "Schedule", "item": "사업 기간", "value": "2026년 3월 1일 ~ 2026년 11월 30일 (9개월)", "source_chunk_id": "[제1조 3.]"},
                    {"category": "Schedule", "item": "최종 검수 및 정산 완료일", "value": "2026년 8월 31일", "source_chunk_id": "[부록 3]"}
                ]
            },
            "agent_b_output": {
                "validation_status": "FAIL",
                "issues_found": [
                    {
                        "rule_id": "VAL-RULE-01",
                        "severity": "HIGH",
                        "description": "총 계약금(150,000,000원)과 대금 비율 및 금액의 합계가 불일치합니다. 선금(30%, 45,000,000원) + 중도금(40%, 60,000,000원) + 잔금(40%, 60,000,000원)의 비율 합은 110%, 금액 합은 165,000,000원으로 15,000,000원(10%) 초과 계산되어 있습니다.",
                        "evidence": "총 계약금: 150,000,000원 vs 지급 합계: 165,000,000원 (110%)"
                    },
                    {
                        "rule_id": "VAL-RULE-02",
                        "severity": "HIGH",
                        "description": "본문 제4조 4.2항의 DB 스펙(PostgreSQL 15 이상)과 부록 2의 필수 DB 스펙(MySQL 8.0)이 완전히 상충합니다.",
                        "evidence": "본문: PostgreSQL 15 vs 부록 2: MySQL 8.0 (InnoDB)"
                    },
                    {
                        "rule_id": "VAL-RULE-03",
                        "severity": "HIGH",
                        "description": "본문 제1조 3항의 사업 기간 종료일(2026.11.30)과 부록 3의 최종 정산 완료일(2026.08.31) 사이에 약 3개월의 중대한 일정 불일치가 존재합니다.",
                        "evidence": "본문 사업 기간: 2026.11.30 vs 부록 정산 완료일: 2026.08.31"
                    }
                ]
            },
            "agent_c_output": """# 문서 자동 검증 및 분석 보고서

## 1. 검증 총평 (Executive Summary)
- **전체 검증 상태**: FAIL
- **핵심 검증 결과 요약**:
  - 본문과 부록 간의 기술 스펙(DB 엔진) 상충, 사업 기간과 정산 완료일 간의 일정 불일치, 대금 산출 오차 등 총 3건의 치명적 결함(HIGH)이 포착되었습니다.

## 2. 주요 추출 데이터 (Key Extracted Facts)
| 카테고리 | 항목 | 값 | 원문 출처 |
| --- | --- | --- | --- |
| 금융 | 총 계약 금액 | 150,000,000 원 | [제1조 2.] |
| 금융 | 선금 | 45,000,000 원 (30%) | [제2조 1.] |
| 금융 | 중도금 | 60,000,000 원 (40%) | [제2조 2.] |
| 금융 | 잔금 | 60,000,000 원 (40%) | [제2조 3.] |
| 기술 스펙 | 개발 환경 (프레임워크 및 인프라) | Backend: Java 21, Spring Boot 3.x, Frontend: React 19, Docker 및 Kubernetes | [제4조 4.1] |
| 기술 스펙 | 데이터베이스 엔진 | PostgreSQL 15 이상 버전 | [제4조 4.2] |
| 기술 스펙 | 데이터베이스 요구사항 | MySQL 8.0 (InnoDB 엔진) | [부록 2] |
| 일정 | 사업 기간 | 2026년 3월 1일 ~ 2026년 11월 30일 (9개월) | [제1조 3.] |
| 일정 | 최종 검수 및 정산 완료일 | 2026년 8월 31일 | [부록 3] |

## 3. 검증 이슈 및 논리 모순 (Validation Issues)
### 1. 대금 산출 오차 (VAL-RULE-01)
- **중요성**: HIGH
- **설명**: 총 계약금(150,000,000원)과 대금 비율 및 금액의 합계가 불일치합니다. 선금(30%, 45,000,000원) + 중도금(40%, 60,000,000원) + 잔금(40%, 60,000,000원)의 비율 합은 110%, 금액 합은 165,000,000원으로 15,000,000원(10%) 초과 계산되어 있습니다.

### 2. 본문 vs 부록 기술 스펙 상충 (VAL-RULE-02)
- **중요성**: HIGH
- **설명**: 본문 제4조 4.2항(PostgreSQL 15 이상)과 부록 2(MySQL 8.0)의 DB 엔진 요구사항이 상충합니다.

### 3. 사업 기간 vs 부록 일정 불일치 (VAL-RULE-03)
- **중요성**: HIGH
- **설명**: 본문 제1조 3항의 사업 기간 종료일(2026.11.30)과 부록 3의 최종 정산 완료일(2026.08.31) 사이에 약 3개월의 중대한 일정 불일치가 존재합니다.

## 4. 종합 조치 권고사항 (Actionable Recommendations)
- **1) 대금 지급 비율/금액 수정안**: 잔금 비율 및 금액을 30%, 45,000,000 원으로 조정하여 총액(150,000,000 원) 및 총비율(100%)과 일치시킵니다.
- **2) DB 기술 스펙 단일화 방안**: 본문과 부록 중 PostgreSQL 15 이상 또는 MySQL 8.0으로 표준 DB 엔진을 단일화합니다.
- **3) 사업 기간 및 정산 일정 통일 방안**: 사업 기간 종료일과 부록 3의 최종 정산일을 일치시켜 일정 상의 모순을 해결합니다.
""",
            "rag_contexts": [
                type("Doc", (), {"page_content": "[제1조 2.] 총 계약 금액: 금 150,000,000 원\n[제2조] 선금 4,500만(30%), 중도금 6,000만(40%), 잔금 6,000만(40%)", "metadata": {"chunk_id": "chunk_0"}})(),
                type("Doc", (), {"page_content": "[제4조 4.1] 개발 환경: Backend: Java 21, Spring Boot 3.x, Frontend: React 19, Docker 및 Kubernetes\n[제4조 4.2] DB: PostgreSQL 15 이상", "metadata": {"chunk_id": "chunk_1"}})(),
                type("Doc", (), {"page_content": "[부록 2] DB 요구사항: MySQL 8.0 필수\n[부록 3] 최종 검수 및 정산 완료일: 2026년 8월 31일", "metadata": {"chunk_id": "chunk_2"}})()
            ]
        }
        st.toast("🎨 Corporate Trust 디자인 데모 데이터가 로드되었습니다!", icon="✨")

    st.divider()
    st.subheader("📂 문서 업로드")
    uploaded_file = st.file_uploader("검증할 PDF 또는 TXT/MD 문서 선택", type=["pdf", "txt", "md"])
    
    query_hint = st.text_input("RAG 시맨틱 검색 힌트", value="총 계약 금액, 선금, 중도금, 잔금, 백엔드/프론트엔드/DB 기술 스펙, 사업 기간 및 부록 정산 완료일")

    run_button = st.button("🚀 Document_Agent 검증 시작", type="primary", use_container_width=True)
    
    st.divider()
    # VectorDB 캐시 초기화 버튼
    if st.button("🧹 VectorDB 캐시 초기화", use_container_width=True):
        pipeline = Document_Agent_Pipeline()
        pipeline.vector_manager.reset_collection()
        st.session_state.pipeline_results = None
        st.session_state.uploaded_file_path = None
        st.success("ChromaDB 캐시가 성공적으로 초기화되었습니다.")

# ---------------------------------------------------------------------------
# 5. 파이프라인 구동 및 이벤트 처리
# ---------------------------------------------------------------------------
if run_button:
    if uploaded_file is None:
        st.error("⚠️ 검증을 시작하려면 먼저 PDF 또는 TXT/MD 문서를 업로드해 주세요.")
    else:
        # 업로드된 파일을 임시 디렉터리에 로컬 저장
        temp_dir = "./temp_uploads"
        os.makedirs(temp_dir, exist_ok=True)
        file_path = os.path.join(temp_dir, uploaded_file.name)
        
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.session_state.uploaded_file_path = file_path

        # 파이프라인 실행 상태 진행률 표시기 초기화
        status_container = st.status("🔍 Document_Agent 파이프라인 실행 중...", expanded=True)
        progress_bar = status_container.progress(0.0)

        def update_ui_status(msg: str, progress: float):
            """Streamlit UI 상태 메시지 및 프로그레스 바를 갱신하는 콜백 함수"""
            status_container.write(f"**[{int(progress * 100)}%]** {msg}")
            progress_bar.progress(progress)

        try:
            # Document_Agent 통합 파이프라인 실행
            pipeline = Document_Agent_Pipeline()
            results = pipeline.run_pipeline(
                file_path=file_path,
                query_hint=query_hint,
                status_callback=update_ui_status
            )
            st.session_state.pipeline_results = results
            status_container.update(label="✅ Document_Agent 문서 검증 완료!", state="complete", expanded=False)
            st.toast("문서 검증이 성공적으로 완료되었습니다!", icon="🎉")
        except Exception as e:
            status_container.update(label=f"❌ 파이프라인 실행 중 오류 발생: {str(e)}", state="error")
            st.error(f"오류 상세: {str(e)}")

# ---------------------------------------------------------------------------
# 6. 메인 결과 및 Metrics Bar Output
# ---------------------------------------------------------------------------
if st.session_state.pipeline_results is not None:
    results = st.session_state.pipeline_results
    agent_a = results["agent_a_output"]
    agent_b = results["agent_b_output"]
    agent_c = results["agent_c_output"]
    
    facts_list = agent_a.get("extracted_facts", [])
    issues_list = agent_b.get("issues_found", [])
    status_str = agent_b.get("validation_status", "WARNING")

    # Metrics Summary Stats Bar (4-Column Grid)
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    
    with col_m1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">추출 팩트 수</div>
            <div class="stat-value">{len(facts_list)} 건</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m2:
        high_issues = [i for i in issues_list if i.get("severity") == "HIGH"]
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">치명적 결함 (HIGH)</div>
            <div class="stat-value" style="color: #ef4444;">{len(high_issues)} 건</div>
        </div>
        """, unsafe_allow_html=True)

    with col_m3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">전체 포착 이슈</div>
            <div class="stat-value" style="color: #f59e0b;">{len(issues_list)} 건</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m4:
        badge_html = {
            "PASS": '<span class="badge-pass">PASS</span>',
            "WARNING": '<span class="badge-warning">WARNING</span>',
            "FAIL": '<span class="badge-fail">FAIL</span>'
        }.get(status_str, '<span class="badge-warning">UNKNOWN</span>')
        
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">검증 최종 상태</div>
            <div style="margin-top: 8px;">{badge_html}</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # 3개 결과 탭 생성
    tab1, tab2, tab3 = st.tabs(["🤖 Multi-Agent 검증 결과", "📄 경영진 보고서 (Markdown)", "🔍 RAG VectorDB 검색 문맥"])

    # TAB 1: Agent A/B 정형 데이터 및 이슈 카드
    with tab1:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("#### 📥 팩트 추출 분석가: 전수 추출 팩트 & 기술 스펙")
            st.caption("문서에서 RAG 검색을 통해 추출된 기술 스펙(Java/React/DB), 일정 및 대금 조건 목록입니다.")
            
            if facts_list:
                st.dataframe(facts_list, use_container_width=True)
            else:
                st.info("추출된 팩트 데이터가 없습니다.")

            with st.expander("팩트 추출 분석가 원본 JSON 데이터"):
                st.json(agent_a)

        with col2:
            st.markdown("#### 🛡️ 논리 검증 분석가: 교차 검증 결함 이슈 목록")
            st.caption("대금 산출 오차(VAL-RULE-01), DB 기술 스펙 상충(VAL-RULE-02), 일정 모순(VAL-RULE-03) 감지 결과입니다.")
            
            if issues_list:
                for issue in issues_list:
                    severity = issue.get("severity", "MID")
                    card_class = "issue-card-high" if severity == "HIGH" else "issue-card-mid"
                    badge_color = "#ef4444" if severity == "HIGH" else "#f59e0b"
                    
                    st.markdown(f"""
                    <div class="{card_class}">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                            <span style="font-weight: 800; font-size: 1.05rem; color: #f8fafc;">[{issue.get('rule_id', 'RULE')}]</span>
                            <span style="background: {badge_color}; color: white; padding: 2px 10px; border-radius: 9999px; font-size: 0.75rem; font-weight: 700;">{severity}</span>
                        </div>
                        <div style="color: #cbd5e1; font-size: 0.95rem; line-height: 1.5;">{issue.get('description', '')}</div>
                        <div class="evidence-box">
                            <b>증거:</b> {issue.get('evidence', '')}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("발견된 논리적 모순이나 감지된 결함 이슈가 없습니다.")

            with st.expander("논리 검증 분석가 원본 JSON 데이터"):
                st.json(agent_b)

    # TAB 2: 경영진 보고서 작성관 최종 경영진 보고서 및 다운로드
    with tab2:
        st.markdown("#### 📄 경영진 보고서 작성관: 경영진 종합 분석 보고서")
        
        # Markdown 보고서 다운로드 버튼
        doc_name = os.path.basename(st.session_state.uploaded_file_path or "document")
        st.download_button(
            label="📥 Markdown 보고서 파일 다운로드",
            data=agent_c,
            file_name=f"Document_Agent_Report_{doc_name}.md",
            mime="text/markdown",
            type="primary"
        )
        
        st.divider()
        st.markdown(agent_c)

    # TAB 3: RAG 검색 VectorDB Chunk 뷰어
    with tab3:
        st.markdown("#### 🔍 RAG 시맨틱 검색 결과 Chunk")
        st.caption("ChromaDB에서 검색되어 팩트 추출 분석가에 전달된 문서 Context 문단들입니다.")
        
        rag_docs = results.get("rag_contexts", [])
        for idx, doc in enumerate(rag_docs):
            chunk_id = doc.metadata.get("chunk_id", f"chunk_{idx}") if hasattr(doc, "metadata") else f"chunk_{idx}"
            content_text = doc.page_content if hasattr(doc, "page_content") else str(doc)
            meta_dict = doc.metadata if hasattr(doc, "metadata") else {}
            
            with st.expander(f"📌 Chunk [{chunk_id}]"):
                st.write(content_text)
                st.caption(f"Metadata: {meta_dict}")

else:
    st.info("👈 사이드바에서 **[✨ 데모 데이터로 디자인 미리보기]** 버튼을 누르시거나 문서를 업로드 후 **[Document_Agent 검증 시작]**을 눌러주세요.")
