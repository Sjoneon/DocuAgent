"""
DocuAgent Document Processor Module
====================================
PDF 및 TXT/MD 문서 수집, 텍스트 분할(Chunking) 및 출처 메타데이터 관리 모듈.
RAG 파이프라인에서 시맨틱 검색이 용이하도록 문서 청크를 적정 크기로 나눕니다.
"""

import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader, TextLoader  # type: ignore
from langchain_text_splitters import RecursiveCharacterTextSplitter  # type: ignore
from langchain_core.documents import Document  # type: ignore

class DocumentProcessor:
    """
    문서 로드 및 텍스트 분할을 전담하는 프로세서 클래스.
    """
    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 80):
        """
        DocumentProcessor 초기화 메서드.
        
        Args:
            chunk_size (int): 분할할 텍스트 청크의 최대 글자 수 (기본 600자)
            chunk_overlap (int): 청크 간 문맥 유지를 위해 오버랩할 글자 수 (기본 80자)
        """
        # 문맥 단절을 최소화하기 위해 줄바꿈, 온점, 띄어쓰기 순으로 구분자를 적용하는 분할기 초기화
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ".", " ", ""],
        )

    def load_document(self, file_path: str) -> List[Document]:
        """
        파일 확장자(.pdf, .txt, .md)에 따라 알맞은 LangChain Loader를 선택하여 원본 문서를 읽어옵니다.
        
        Args:
            file_path (str): 읽어올 문서 파일의 절대/상대 경로
            
        Returns:
            List[Document]: 로드된 원본 LangChain Document 리스트
            
        Raises:
            FileNotFoundError: 파일이 존재하지 않을 때 발생
            ValueError: 지원하지 않는 파일 형식일 때 발생
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"문서 파일을 찾을 수 없습니다: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
        elif ext in [".txt", ".md"]:
            loader = TextLoader(file_path, encoding="utf-8")
        else:
            raise ValueError(f"지원하지 않는 파일 형식입니다: {ext} (PDF 또는 TXT/MD만 지원)")

        documents = loader.load()
        return documents

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        로드된 원본 문서들을 지정된 Chunk 크기로 나눈 뒤, 각 청크에 추적용 고유 ID(chunk_id)를 부여합니다.
        
        Args:
            documents (List[Document]): 로드된 원본 문서 리스트
            
        Returns:
            List[Document]: 분할 및 메타데이터가 추가된 Document 청크 리스트
        """
        chunks = self.text_splitter.split_documents(documents)
        # 출처 추적을 위해 각 Chunk 메타데이터에 chunk_id 할당 (예: chunk_0, chunk_1)
        for idx, chunk in enumerate(chunks):
            chunk.metadata["chunk_id"] = f"chunk_{idx}"
        return chunks

    def process_file(self, file_path: str) -> List[Document]:
        """
        문서 로드부터 Chunk 분할까지 한 번에 수행하는 메인 처리 메서드.
        
        Args:
            file_path (str): 처리할 문서 파일 경로
            
        Returns:
            List[Document]: 최종 분할 완료된 Document 청크 리스트
        """
        raw_docs = self.load_document(file_path)
        chunks = self.split_documents(raw_docs)
        return chunks
