"""Tests for retrieval components."""

import pytest
import numpy as np
from src.utils.config import Config
from src.retrieval.embeddings import EmbeddingModel
from src.retrieval.vector_store import VectorStore


class TestEmbeddingModel:
    """Tests for EmbeddingModel."""
    
    @pytest.fixture
    def config(self):
        """Create test configuration."""
        return Config()
    
    @pytest.fixture
    def embedding_model(self, config):
        """Create embedding model instance."""
        return EmbeddingModel(config)
    
    def test_embed_text(self, embedding_model):
        """Test single text embedding."""
        text = "This is a test sentence."
        embedding = embedding_model.embed_text(text)
        
        assert isinstance(embedding, np.ndarray)
        assert len(embedding.shape) == 1
        assert embedding.shape[0] == embedding_model.get_dimension()
    
    def test_embed_texts(self, embedding_model):
        """Test batch text embedding."""
        texts = [
            "First test sentence.",
            "Second test sentence.",
            "Third test sentence."
        ]
        embeddings = embedding_model.embed_texts(texts)
        
        assert isinstance(embeddings, np.ndarray)
        assert embeddings.shape[0] == len(texts)
        assert embeddings.shape[1] == embedding_model.get_dimension()
    
    def test_cache(self, embedding_model):
        """Test embedding cache."""
        text = "Cached sentence."
        
        # First call
        embedding1 = embedding_model.embed_text(text)
        
        # Second call (should use cache)
        embedding2 = embedding_model.embed_text(text)
        
        np.testing.assert_array_equal(embedding1, embedding2)


class TestVectorStore:
    """Tests for VectorStore."""
    
    @pytest.fixture
    def config(self):
        """Create test configuration."""
        return Config()
    
    @pytest.fixture
    def vector_store(self, config):
        """Create vector store instance."""
        return VectorStore(config, embedding_dim=384)
    
    def test_add_documents(self, vector_store):
        """Test adding documents."""
        documents = ["Doc 1", "Doc 2", "Doc 3"]
        embeddings = np.random.rand(3, 384).astype('float32')
        
        vector_store.add_documents(documents, embeddings)
        
        stats = vector_store.get_stats()
        assert stats['num_documents'] == 3
    
    def test_search(self, vector_store):
        """Test document search."""
        documents = ["Doc 1", "Doc 2", "Doc 3"]
        embeddings = np.random.rand(3, 384).astype('float32')
        
        vector_store.add_documents(documents, embeddings)
        
        query_embedding = np.random.rand(384).astype('float32')
        results = vector_store.search(query_embedding, top_k=2)
        
        assert len(results) == 2
        assert all(isinstance(r, tuple) and len(r) == 3 for r in results)
