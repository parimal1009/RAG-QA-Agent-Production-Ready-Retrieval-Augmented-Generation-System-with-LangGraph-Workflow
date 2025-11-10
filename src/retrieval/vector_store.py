"""FAISS vector store implementation with persistence."""

import os
import pickle
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np

from ..utils.config import Config
from ..utils.logger import setup_logger


logger = setup_logger(__name__)


class VectorStore:
    """FAISS vector store with persistence and metadata management."""
    
    def __init__(self, config: Config, embedding_dim: int):
        """Initialize vector store.
        
        Args:
            config: Application configuration
            embedding_dim: Dimension of embedding vectors
        """
        self.config = config
        self.embedding_dim = embedding_dim
        self.index_path = config.vector_store.index_path
        
        # Initialize FAISS index
        if config.vector_store.metric == "cosine":
            # Normalize vectors for cosine similarity
            self.index = faiss.IndexFlatIP(embedding_dim)
        else:
            # L2 distance
            self.index = faiss.IndexFlatL2(embedding_dim)
        
        # Metadata storage
        self.documents: List[str] = []
        self.metadata: List[Dict] = []
        
        logger.info(f"Initialized FAISS index (dim: {embedding_dim}, metric: {config.vector_store.metric})")
    
    def add_documents(
        self,
        documents: List[str],
        embeddings: np.ndarray,
        metadata: Optional[List[Dict]] = None
    ):
        """Add documents to the vector store.
        
        Args:
            documents: List of document texts
            embeddings: Document embeddings
            metadata: Optional metadata for each document
        """
        if len(documents) != len(embeddings):
            raise ValueError("Number of documents must match number of embeddings")
        
        # Ensure embeddings are float32
        embeddings = embeddings.astype('float32')
        
        # Normalize for cosine similarity
        if self.config.vector_store.metric == "cosine":
            faiss.normalize_L2(embeddings)
        
        # Add to index
        self.index.add(embeddings)
        
        # Store documents and metadata
        self.documents.extend(documents)
        
        if metadata:
            self.metadata.extend(metadata)
        else:
            self.metadata.extend([{}] * len(documents))
        
        logger.info(f"Added {len(documents)} documents to vector store (total: {len(self.documents)})")
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5
    ) -> List[Tuple[str, float, Dict]]:
        """Search for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            
        Returns:
            List of (document, score, metadata) tuples
        """
        if len(self.documents) == 0:
            logger.warning("Vector store is empty")
            return []
        
        # Ensure query is float32 and 2D
        query_embedding = query_embedding.astype('float32').reshape(1, -1)
        
        # Normalize for cosine similarity
        if self.config.vector_store.metric == "cosine":
            faiss.normalize_L2(query_embedding)
        
        # Search
        top_k = min(top_k, len(self.documents))
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Prepare results
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                results.append((
                    self.documents[idx],
                    float(dist),
                    self.metadata[idx]
                ))
        
        logger.info(f"Retrieved {len(results)} documents")
        return results
    
    def save(self, path: Optional[str] = None):
        """Save vector store to disk.
        
        Args:
            path: Optional custom path (uses config path if not provided)
        """
        save_path = path or self.index_path
        save_dir = Path(save_path).parent
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, f"{save_path}.index")
        
        # Save documents and metadata
        with open(f"{save_path}.pkl", 'wb') as f:
            pickle.dump({
                'documents': self.documents,
                'metadata': self.metadata,
                'embedding_dim': self.embedding_dim
            }, f)
        
        logger.info(f"Vector store saved to {save_path}")
    
    def load(self, path: Optional[str] = None) -> bool:
        """Load vector store from disk.
        
        Args:
            path: Optional custom path (uses config path if not provided)
            
        Returns:
            True if loaded successfully, False otherwise
        """
        load_path = path or self.index_path
        
        if not os.path.exists(f"{load_path}.index"):
            logger.warning(f"No saved index found at {load_path}")
            return False
        
        try:
            # Load FAISS index
            self.index = faiss.read_index(f"{load_path}.index")
            
            # Load documents and metadata
            with open(f"{load_path}.pkl", 'rb') as f:
                data = pickle.load(f)
                self.documents = data['documents']
                self.metadata = data['metadata']
                self.embedding_dim = data['embedding_dim']
            
            logger.info(f"Vector store loaded from {load_path} ({len(self.documents)} documents)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load vector store: {str(e)}")
            return False
    
    def get_stats(self) -> Dict:
        """Get vector store statistics.
        
        Returns:
            Dictionary with statistics
        """
        return {
            'num_documents': len(self.documents),
            'embedding_dim': self.embedding_dim,
            'index_size': self.index.ntotal
        }
