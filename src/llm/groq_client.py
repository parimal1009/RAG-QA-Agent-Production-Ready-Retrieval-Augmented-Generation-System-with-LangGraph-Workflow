"""Groq LLM client implementation."""

import time
from typing import Dict, List, Optional

from groq import Groq
from langchain_groq import ChatGroq

from ..utils.config import Config
from ..utils.logger import setup_logger


logger = setup_logger(__name__)


class GroqClient:
    """Groq LLM client with retry logic and token tracking."""
    
    def __init__(self, config: Config):
        """Initialize Groq client.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.api_key = config.groq_api_key
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        # Initialize Groq client
        self.client = Groq(api_key=self.api_key)
        
        # Initialize LangChain Groq
        self.llm = ChatGroq(
            groq_api_key=self.api_key,
            model_name=config.llm.model,
            temperature=config.llm.temperature,
            max_tokens=config.llm.max_tokens,
        )
        
        # Token usage tracking
        self.total_tokens = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0
        
        logger.info(f"Initialized Groq client with model: {config.llm.model}")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ) -> str:
        """Generate text using Groq API with retry logic.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_retries: Maximum number of retry attempts
            retry_delay: Delay between retries in seconds
            
        Returns:
            Generated text
            
        Raises:
            Exception: If all retry attempts fail
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.config.llm.model,
                    messages=messages,
                    temperature=self.config.llm.temperature,
                    max_tokens=self.config.llm.max_tokens,
                    top_p=self.config.llm.top_p,
                )
                
                # Track token usage
                if hasattr(response, 'usage'):
                    self.total_tokens += response.usage.total_tokens
                    self.prompt_tokens += response.usage.prompt_tokens
                    self.completion_tokens += response.usage.completion_tokens
                
                result = response.choices[0].message.content
                logger.debug(f"Generated response (tokens: {response.usage.total_tokens})")
                
                return result
                
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {str(e)}")
                
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (attempt + 1))
                else:
                    logger.error(f"All retry attempts failed: {str(e)}")
                    raise
    
    def get_langchain_llm(self) -> ChatGroq:
        """Get LangChain-compatible LLM instance.
        
        Returns:
            ChatGroq instance
        """
        return self.llm
    
    def get_token_usage(self) -> Dict[str, int]:
        """Get token usage statistics.
        
        Returns:
            Dictionary with token usage stats
        """
        return {
            "total_tokens": self.total_tokens,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens
        }
    
    def reset_token_usage(self):
        """Reset token usage counters."""
        self.total_tokens = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0
        logger.info("Token usage counters reset")
