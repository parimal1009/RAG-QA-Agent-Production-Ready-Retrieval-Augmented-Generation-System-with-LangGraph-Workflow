"""HuggingFace embeddings implementation with caching."""

from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer

from ..utils.config import Config
from ..utils.logger import setup_logger


logger = setup_logger(__name__)


class EmbeddingModel:
    """HuggingFace embedding model with caching and normalization."""
    
    def __init__(self, config: Config):
        """Initialize embedding model.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.model_name = config.embeddings.model
        self.device = config.embeddings.device
        self.normalize = config.embeddings.normalize
        
        logger.info(f"Loading embedding model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name, device=self.device)
        
        # Cache for embeddings
        self._cache = {}
        
        logger.info(f"Embedding model loaded successfully (dimension: {self.get_dimension()})")
    
    def embed_text(self, text: str) -> np.ndarray:
        """Embed a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        # Check cache
        if text in self._cache:
            logger.debug("Using cached embedding")
            return self._cache[text]
        
        # Generate embedding
        embedding = self.model.encode(
            text,
            normalize_embeddings=self.normalize,
            show_progress_bar=False
        )
        
        # Cache the result
        self._cache[text] = embedding
        
        return embedding
    
    def embed_texts(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """Embed multiple texts in batches.
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            
        Returns:
            Array of embedding vectors
        """
        logger.info(f"Embedding {len(texts)} texts")
        
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=self.normalize,
            batch_size=batch_size,
            show_progress_bar=True
        )
        
        return embeddings
    
    def get_dimension(self) -> int:
        """Get embedding dimension.
        
        Returns:
            Embedding dimension
        """
        return self.model.get_sentence_embedding_dimension()
    
    def clear_cache(self):
        """Clear embedding cache."""
        self._cache.clear()
        logger.info("Embedding cache cleared")
