"""RAG retrieval logic with document processing."""

import re
from pathlib import Path
from typing import List, Dict, Tuple, Optional

from ..utils.config import Config
from ..utils.logger import setup_logger
from .embeddings import EmbeddingModel
from .vector_store import VectorStore


logger = setup_logger(__name__)


class RAGRetriever:
    """RAG retriever with document chunking and retrieval."""
    
    def __init__(self, config: Config):
        """Initialize RAG retriever.
        
        Args:
            config: Application configuration
        """
        self.config = config
        
        # Initialize embedding model
        self.embedding_model = EmbeddingModel(config)
        
        # Initialize vector store
        self.vector_store = VectorStore(
            config,
            self.embedding_model.get_dimension()
        )
        
        logger.info("RAG retriever initialized")
    
    def chunk_text(self, text: str, source: str = "") -> List[Dict]:
        """Chunk text into smaller pieces with overlap.
        
        Args:
            text: Text to chunk
            source: Source identifier for the text
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        chunk_size = self.config.retrieval.chunk_size
        chunk_overlap = self.config.retrieval.chunk_overlap
        
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Split into chunks
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            chunks.append({
                'text': chunk_text,
                'source': source,
                'start': start,
                'end': min(end, len(text))
            })
            
            start += chunk_size - chunk_overlap
        
        logger.info(f"Created {len(chunks)} chunks from text (source: {source})")
        return chunks
    
    def load_documents(self, document_paths: List[str]):
        """Load and process documents into vector store.
        
        Args:
            document_paths: List of paths to document files
        """
        all_chunks = []
        all_metadata = []
        
        for doc_path in document_paths:
            path = Path(doc_path)
            
            if not path.exists():
                logger.warning(f"Document not found: {doc_path}")
                continue
            
            # Read document
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Chunk document
            chunks = self.chunk_text(content, source=path.name)
            
            for chunk in chunks:
                all_chunks.append(chunk['text'])
                all_metadata.append({
                    'source': chunk['source'],
                    'start': chunk['start'],
                    'end': chunk['end']
                })
        
        if not all_chunks:
            logger.warning("No chunks created from documents")
            return
        
        # Generate embeddings
        logger.info(f"Generating embeddings for {len(all_chunks)} chunks")
        embeddings = self.embedding_model.embed_texts(all_chunks)
        
        # Add to vector store
        self.vector_store.add_documents(all_chunks, embeddings, all_metadata)
        
        logger.info(f"Loaded {len(document_paths)} documents into vector store")
    
    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None
    ) -> List[Dict]:
        """Retrieve relevant documents for a query.
        
        Args:
            query: Query text
            top_k: Number of documents to retrieve (uses config if not provided)
            
        Returns:
            List of retrieved document dictionaries with text, score, and metadata
        """
        if top_k is None:
            top_k = self.config.retrieval.top_k
        
        # Generate query embedding
        query_embedding = self.embedding_model.embed_text(query)
        
        # Search vector store
        results = self.vector_store.search(query_embedding, top_k)
        
        # Format results
        retrieved_docs = []
        for text, score, metadata in results:
            retrieved_docs.append({
                'text': text,
                'score': score,
                'source': metadata.get('source', 'unknown'),
                'start': metadata.get('start', 0),
                'end': metadata.get('end', 0)
            })
        
        logger.info(f"Retrieved {len(retrieved_docs)} documents for query")
        return retrieved_docs
    
    def save_index(self):
        """Save vector store index to disk."""
        self.vector_store.save()
    
    def load_index(self) -> bool:
        """Load vector store index from disk.
        
        Returns:
            True if loaded successfully, False otherwise
        """
        return self.vector_store.load()
    
    def get_stats(self) -> Dict:
        """Get retriever statistics.
        
        Returns:
            Dictionary with statistics
        """
        return self.vector_store.get_stats()
