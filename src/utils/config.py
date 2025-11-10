"""Configuration management for the RAG agent."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM configuration."""
    provider: str = "groq"
    model: str = "llama-3.3-70b-versatile"
    temperature: float = 0.1
    max_tokens: int = 1024
    top_p: float = 0.9


class EmbeddingsConfig(BaseModel):
    """Embeddings configuration."""
    model: str = "BAAI/bge-small-en-v1.5"
    device: str = "cpu"
    normalize: bool = True


class RetrievalConfig(BaseModel):
    """Retrieval configuration."""
    top_k: int = 5
    chunk_size: int = 500
    chunk_overlap: int = 50
    search_type: str = "similarity"


class VectorStoreConfig(BaseModel):
    """Vector store configuration."""
    type: str = "faiss"
    index_path: str = "./data/processed/faiss_index"
    metric: str = "cosine"


class AgentConfig(BaseModel):
    """Agent configuration."""
    max_iterations: int = 3
    reflection_threshold: float = 7.0
    enable_reflection: bool = True


class Config:
    """Main configuration class."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration.
        
        Args:
            config_path: Path to YAML configuration file
        """
        # Load environment variables
        load_dotenv()
        
        # Load YAML config
        if config_path is None:
            config_path = os.path.join(
                Path(__file__).parent.parent.parent,
                "config",
                "config.yaml"
            )
        
        with open(config_path, 'r') as f:
            self._config = yaml.safe_load(f)
        
        # Initialize config models
        self.llm = LLMConfig(**self._config.get('llm', {}))
        self.embeddings = EmbeddingsConfig(**self._config.get('embeddings', {}))
        self.retrieval = RetrievalConfig(**self._config.get('retrieval', {}))
        self.vector_store = VectorStoreConfig(**self._config.get('vector_store', {}))
        self.agent = AgentConfig(**self._config.get('agent', {}))
        
        # Environment variables override
        self.groq_api_key = os.getenv('GROQ_API_KEY', '')
        self.langchain_api_key = os.getenv('LANGCHAIN_API_KEY', '')
        self.langchain_tracing = os.getenv('LANGCHAIN_TRACING_V2', 'false').lower() == 'true'
        self.langchain_project = os.getenv('LANGCHAIN_PROJECT', 'rag-qa-agent')
        
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key.
        
        Args:
            key: Configuration key (dot notation supported)
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
                
        return value if value is not None else default
