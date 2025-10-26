"""RAG indexer for PDF document querying."""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from loguru import logger

try:
    import chromadb
    from chromadb.config import Settings

    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logger.warning("ChromaDB not available - RAG indexing will be disabled")

try:
    from sentence_transformers import SentenceTransformer

    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence-transformers not available - using basic embeddings")

from core.types import PDFDocument, Config


class RAGIndexer:
    """RAG system for PDF document querying using ChromaDB."""

    def __init__(self, config: Config):
        """Initialize the RAG indexer."""
        self.config = config
        self.enable_rag = config.pdfs.get("enable_rag", True)
        self.embedding_model_name = config.pdfs.get(
            "embedding_model", "sentence-transformers/all-MiniLM-L6-v2"
        )

        self.client: Optional[chromadb.Client] = None
        self.collection: Optional[chromadb.Collection] = None
        self.embedding_model: Optional[SentenceTransformer] = None

        if not self.enable_rag:
            logger.info("RAG is disabled in config")
            return

        self._initialize()

    def _initialize(self) -> None:
        """Initialize ChromaDB and embedding model."""
        if not CHROMADB_AVAILABLE:
            logger.error("ChromaDB not installed - RAG will not work")
            return

        try:
            # Initialize ChromaDB
            persist_dir = Path("data/cache/chromadb")
            persist_dir.mkdir(parents=True, exist_ok=True)

            self.client = chromadb.Client(
                Settings(
                    persist_directory=str(persist_dir),
                    anonymized_telemetry=False,
                )
            )

            # Create or get collection
            self.collection = self.client.get_or_create_collection(
                name="technofunda_reports",
                metadata={"description": "TechnoFunda research reports"},
            )

            # Initialize embedding model
            if SENTENCE_TRANSFORMERS_AVAILABLE:
                self.embedding_model = SentenceTransformer(
                    self.embedding_model_name.split("/")[-1]
                )
                logger.info(f"Initialized embedding model: {self.embedding_model_name}")
            else:
                logger.warning("Using basic embeddings - results may be less accurate")

        except Exception as e:
            logger.error(f"Failed to initialize RAG indexer: {e}")

    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Text to chunk
            chunk_size: Size of each chunk in characters
            overlap: Overlap between chunks

        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap

        return chunks

    def index_documents(self, documents: List[PDFDocument]) -> None:
        """
        Build embeddings index from PDF documents.

        Args:
            documents: List of PDFDocument objects to index
        """
        if not self.enable_rag or not self.collection:
            logger.warning("RAG not enabled or not initialized")
            return

        logger.info(f"Indexing {len(documents)} documents")

        all_chunks = []
        all_metadatas = []
        all_ids = []

        for doc in documents:
            # Split document into chunks
            chunks = self._chunk_text(doc.text)

            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc.filename}__chunk_{i}"
                all_chunks.append(chunk)
                all_metadatas.append(
                    {
                        "filename": doc.filename,
                        "chunk_index": i,
                        "num_pages": doc.num_pages,
                    }
                )
                all_ids.append(chunk_id)

        # Add to ChromaDB
        try:
            # Check if already indexed
            existing_ids = set(self.collection.get()["ids"])
            new_chunks = []
            new_metadatas = []
            new_ids = []

            for chunk, metadata, chunk_id in zip(all_chunks, all_metadatas, all_ids):
                if chunk_id not in existing_ids:
                    new_chunks.append(chunk)
                    new_metadatas.append(metadata)
                    new_ids.append(chunk_id)

            if new_chunks:
                self.collection.add(
                    documents=new_chunks,
                    metadatas=new_metadatas,
                    ids=new_ids,
                )
                logger.info(f"Indexed {len(new_chunks)} new chunks")
            else:
                logger.info("All documents already indexed")

        except Exception as e:
            logger.error(f"Failed to index documents: {e}")

    def query(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query the index for relevant passages.

        Args:
            query: Search query (e.g., "What is the view on ticker XYZ?")
            top_k: Number of results to return

        Returns:
            List of relevant passages with metadata
        """
        if not self.enable_rag or not self.collection:
            logger.warning("RAG not enabled or not initialized")
            return []

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
            )

            passages = []
            for i in range(len(results["ids"][0])):
                passages.append(
                    {
                        "text": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i] if "distances" in results else None,
                    }
                )

            logger.info(f"Found {len(passages)} relevant passages for query")
            return passages

        except Exception as e:
            logger.error(f"Failed to query index: {e}")
            return []

    def query_ticker(self, ticker: str, company_name: Optional[str] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query for information about a specific ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name
            top_k: Number of results to return

        Returns:
            List of relevant passages
        """
        query = f"Analysis and recommendation for {ticker}"
        if company_name:
            query += f" {company_name}"
        query += " stock. Price target, rating, outlook, and key points."

        return self.query(query, top_k)

    def clear_index(self) -> None:
        """Clear the entire index."""
        if self.collection:
            try:
                self.client.delete_collection("technofunda_reports")
                self.collection = self.client.create_collection(
                    name="technofunda_reports",
                    metadata={"description": "TechnoFunda research reports"},
                )
                logger.info("Cleared RAG index")
            except Exception as e:
                logger.error(f"Failed to clear index: {e}")

