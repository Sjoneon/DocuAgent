"""
DocuAgent Multi-Agent Orchestrator Pipeline
==============================================
문서 처리 ➔ RAG VectorStore ➔ Agent A ➔ Agent B ➔ Agent C 통합 파이프라인.
전체 프로세스의 진행 상황(Progress Bar) 콜백 기능을 통합하여 제공합니다.
"""

import os
from typing import Dict, Any, Callable, Optional
from .document_processor import DocumentProcessor
from .vector_store import VectorStoreManager
from .agent_a import AgentAExtraction
from .agent_b import AgentBValidation
from .agent_c import AgentCReport

class DocuAgentPipeline:
    """
    DocuAgent 전체 RAG 및 Multi-Agent 구동을 통합 관리하는 오케스트레이터 파이프라인 클래스.
    """
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        DocuAgentPipeline 초기화 메서드.
        
        Args:
            persist_directory (str): ChromaDB 영속화 데이터 저장 디렉터리
        """
        self.doc_processor = DocumentProcessor()
        self.vector_manager = VectorStoreManager(persist_directory=persist_directory)
        self.agent_a = AgentAExtraction()
        self.agent_b = AgentBValidation()
        self.agent_c = AgentCReport()

    def run_pipeline(
        self,
        file_path: str,
        query_hint: str = "문서의 핵심 지표, 계약 조건, 재무 및 일정 팩트",
        status_callback: Optional[Callable[[str, float], None]] = None
    ) -> Dict[str, Any]:
        """
        문서 로드부터 최종 보고서 생성까지 전체 파이프라인을 순차적으로 구동합니다.
        
        [파이프라인 실행 5단계]
        1단계: DocumentProcessor를 통한 문서 수집 및 Chunking 분할 (15%)
        2단계: VectorStoreManager를 통한 ChromaDB 인덱싱 및 시맨틱 검색 (35%)
        3단계: Agent A를 통한 전수 팩트 및 기술 스펙 추출 (55%)
        4단계: Agent B를 통한 대금/DB스펙상충/일정모순 교차 검증 (75%)
        5단계: Agent C를 통한 경영진 마크다운 보고서 자동 생성 (90% ~ 100%)
        
        Args:
            file_path (str): 분석 및 검증할 PDF 또는 TXT 파일 경로
            query_hint (str): RAG 검색 시 사용할 핵심 지표 힌트 키워드
            status_callback (Optional[Callable[[str, float], None]]): Streamlit/CLI용 상태 업데이트 콜백 함수
            
        Returns:
            Dict[str, Any]: {
                "chunks": 생성된 전체 문서 청크 리스트,
                "rag_contexts": 시맨틱 검색된 핵심 청크 리스트,
                "agent_a_output": Agent A 추출 팩트 딕셔너리,
                "agent_b_output": Agent B 교차 검증 로그 딕셔너리,
                "agent_c_output": Agent C 최종 Markdown 보고서 문자열
            }
        """
        def update_status(msg: str, progress: float):
            if status_callback:
                status_callback(msg, progress)

        # Step 1: 문서 수집 및 Chunking 분할
        update_status("📄 문서 수집 및 Chunking 진행 중...", 0.15)
        chunks = self.doc_processor.process_file(file_path)
        
        # Step 2: VectorStore 인덱싱 및 RAG 시맨틱 검색 (vLLM 토큰 한도 최적화를 위해 k=3 사용)
        update_status("🔍 VectorDB 인덱싱 및 시맨틱 검색 수행 중...", 0.35)
        self.vector_manager.add_documents(chunks)
        rag_docs = self.vector_manager.search_similar_documents(query_hint, k=3)
        
        # 검색된 청크 텍스트 결합 (검색 결과가 비어있을 경우 예외 방지)
        context_text = "\n\n".join([f"[Chunk ID: {doc.metadata.get('chunk_id', 'unknown')}]\n{doc.page_content}" for doc in rag_docs])
        if not context_text.strip():
            context_text = "\n\n".join([chunk.page_content for chunk in chunks[:3]])

        # Step 3: Agent A - 지표 및 전수 기술 스펙 정형 추출
        update_status("🤖 Agent A: 핵심 지표 및 팩트 데이터 추출 중...", 0.55)
        agent_a_res = self.agent_a.run(context_text)

        # Step 4: Agent B - 대금/DB스펙상충/일정모순 교차 검증
        update_status("🛡️ Agent B: 데이터 논리 및 모순 검증 수행 중...", 0.75)
        agent_b_res = self.agent_b.run(agent_a_res)

        # Step 5: Agent C - 경영진 보고서 자동 생성
        update_status("📝 Agent C: 경영진 종합 보고서 작성 중...", 0.90)
        agent_c_res = self.agent_c.run(agent_a_res, agent_b_res)

        update_status("✅ DocuAgent 파이프라인 검증 완료!", 1.0)

        return {
            "chunks": chunks,
            "rag_contexts": rag_docs,
            "agent_a_output": agent_a_res,
            "agent_b_output": agent_b_res,
            "agent_c_output": agent_c_res
        }
