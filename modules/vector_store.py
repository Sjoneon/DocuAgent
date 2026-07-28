"""
DocuAgent VectorStore Module
============================
한국어 임베딩 모델 기반 ChromaDB 영속화 저장소 관리 및 RAG 시맨틱 검색 모듈.
문서 청크의 벡터화 및 쿼리와의 유사도 검색(Similarity Search)을 전담합니다.
"""

import os
from typing import List, Optional
from langchain_community.vectorstores import Chroma  # type: ignore
from langchain_huggingface import HuggingFaceEmbeddings  # type: ignore
from langchain_core.documents import Document  # type: ignore

class VectorStoreManager:
    """
    ChromaDB 벡터 데이터베이스 저장소 및 한국어 임베딩 검색을 관리하는 매니저 클래스.
    """
    def __init__(
        self,
        persist_directory: str = "./chroma_db",
        model_name: str = "jhgan/ko-sroberta-multitask",
    ):
        """
        VectorStoreManager 초기화 메서드.
        
        Args:
            persist_directory (str): ChromaDB 데이터를 영속적으로 저장할 디렉터리 경로
            model_name (str): 사용할 한국어 문장 임베딩 모델명 (기본: jhgan/ko-sroberta-multitask)
        """
        self.persist_directory = persist_directory
        self.model_name = model_name
        
        # HuggingFace 한국어 임베딩 모델 객체 생성 (CPU 추론 및 L2 정규화 적용)
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.model_name,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        self.vector_store: Optional[Chroma] = None

    def get_or_create_store(self, collection_name: str = "docuagent_collection") -> Chroma:
        """
        ChromaDB 인스턴스를 가져오거나 없으면 초기화하여 반환하는 헬퍼 메서드.
        반환 타입이 Chroma로 보장되어 타입 린터의 NoneType 오류를 예방합니다.
        
        Args:
            collection_name (str): ChromaDB 컬렉션 이름
            
        Returns:
            Chroma: 초기화가 보장된 Chroma 벡터저장소 인스턴스
        """
        if self.vector_store is None:
            self.vector_store = Chroma(
                collection_name=collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory,
            )
        return self.vector_store

    def initialize_store(self, collection_name: str = "docuagent_collection") -> Chroma:
        """
        지정된 컬렉션명으로 ChromaDB 영속화 저장소를 초기화합니다.
        
        Args:
            collection_name (str): ChromaDB 컬렉션 이름
            
        Returns:
            Chroma: 초기화된 Chroma 벡터저장소 객체
        """
        return self.get_or_create_store(collection_name)

    def add_documents(self, documents: List[Document], collection_name: str = "docuagent_collection") -> List[str]:
        """
        문서 Chunk 리스트를 한국어 임베딩하여 ChromaDB 저장소에 추가합니다.
        
        Args:
            documents (List[Document]): 저장할 Document 청크 리스트
            collection_name (str): 대상 컬렉션 이름
            
        Returns:
            List[str]: ChromaDB에 저장된 인덱스 ID 리스트
        """
        store = self.get_or_create_store(collection_name)
        ids = store.add_documents(documents)
        return ids

    def search_similar_documents(self, query: str, k: int = 3, collection_name: str = "docuagent_collection") -> List[Document]:
        """
        검색 쿼리 문자열과 가장 유사도가 높은 문서 Chunk 상위 k개를 검색(RAG Retrieval)합니다.
        vLLM 컨텍스트 한도(4096) 초과 방지를 위해 k=3 기본값 설정.
        
        Args:
            query (str): 검색 힌트 또는 질문 문자열
            k (int): 반환할 상위 유사 문서 청크 수 (기본 3개)
            collection_name (str): 대상 컬렉션 이름
            
        Returns:
            List[Document]: 시맨틱 유사도가 가장 높은 Document 청크 리스트
        """
        store = self.get_or_create_store(collection_name)
        results = store.similarity_search(query, k=k)
        return results

    def reset_collection(self, collection_name: str = "docuagent_collection"):
        """
        저장되어 있는 ChromaDB 컬렉션을 삭제하고 메모리 인스턴스를 초기화합니다.
        
        Args:
            collection_name (str): 삭제할 컬렉션 이름
        """
        if self.vector_store is not None:
            self.vector_store.delete_collection()
            self.vector_store = None
