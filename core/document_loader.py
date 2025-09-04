"""
Document loading utilities for the RAG system
"""
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd

from langchain_community.document_loaders import (
    CSVLoader,
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader
)
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

from config import settings
from utils.logger import log


class DocumentLoader:
    """Handles loading and processing of various document formats."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
        )
    
    def load_csv(self, file_path: str) -> List[Document]:
        """Load CSV files using LangChain's CSVLoader."""
        try:
            log.info(f"Loading CSV file: {file_path}")
            loader = CSVLoader(file_path)
            documents = loader.load()
            log.info(f"Loaded {len(documents)} documents from CSV")
            return documents
        except Exception as e:
            log.error(f"Error loading CSV file {file_path}: {e}")
            raise
    
    def load_pdf(self, file_path: str) -> List[Document]:
        """Load PDF files using PyPDFLoader."""
        try:
            log.info(f"Loading PDF file: {file_path}")
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            log.info(f"Loaded {len(documents)} documents from PDF")
            return documents
        except Exception as e:
            log.error(f"Error loading PDF file {file_path}: {e}")
            raise
    
    def load_docx(self, file_path: str) -> List[Document]:
        """Load DOCX files using Docx2txtLoader."""
        try:
            log.info(f"Loading DOCX file: {file_path}")
            loader = Docx2txtLoader(file_path)
            documents = loader.load()
            log.info(f"Loaded {len(documents)} documents from DOCX")
            return documents
        except Exception as e:
            log.error(f"Error loading DOCX file {file_path}: {e}")
            raise
    
    def load_txt(self, file_path: str) -> List[Document]:
        """Load text files using TextLoader."""
        try:
            log.info(f"Loading text file: {file_path}")
            loader = TextLoader(file_path)
            documents = loader.load()
            log.info(f"Loaded {len(documents)} documents from text file")
            return documents
        except Exception as e:
            log.error(f"Error loading text file {file_path}: {e}")
            raise
    
    def load_document(self, file_path: str) -> List[Document]:
        """Load document based on file extension."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = file_path.suffix.lower()
        
        if file_extension == ".csv":
            return self.load_csv(str(file_path))
        elif file_extension == ".pdf":
            return self.load_pdf(str(file_path))
        elif file_extension == ".docx":
            return self.load_docx(str(file_path))
        elif file_extension == ".txt":
            return self.load_txt(str(file_path))
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into smaller chunks for better retrieval."""
        try:
            log.info(f"Splitting {len(documents)} documents into chunks")
            split_docs = self.text_splitter.split_documents(documents)
            log.info(f"Created {len(split_docs)} document chunks")
            return split_docs
        except Exception as e:
            log.error(f"Error splitting documents: {e}")
            raise
    
    def load_directory(self, directory_path: str) -> List[Document]:
        """Load all supported documents from a directory."""
        directory = Path(directory_path)
        all_documents = []
        
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        log.info(f"Loading documents from directory: {directory_path}")
        
        for file_path in directory.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in settings.SUPPORTED_FORMATS:
                try:
                    documents = self.load_document(str(file_path))
                    all_documents.extend(documents)
                    log.info(f"Loaded {len(documents)} documents from {file_path.name}")
                except Exception as e:
                    log.warning(f"Failed to load {file_path}: {e}")
                    continue
        
        log.info(f"Total documents loaded: {len(all_documents)}")
        return all_documents 