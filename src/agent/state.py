"""State management for the agent workflow."""

from typing import List, Dict, Optional, TypedDict, Annotated
from operator import add


class AgentState(TypedDict):
    """State for the RAG agent workflow.
    
    Attributes:
        query: User query
        plan: Analysis and plan from planning step
        needs_retrieval: Whether retrieval is needed
        retrieved_docs: Retrieved documents
        context: Formatted context for LLM
        answer: Generated answer
        reflection_score: Reflection score (0-10)
        is_relevant: Whether answer is relevant
        should_retry: Whether to retry retrieval
        iteration: Current iteration number
        messages: List of messages for logging
        metadata: Additional metadata
    """
    query: str
    plan: Optional[str]
    needs_retrieval: bool
    retrieved_docs: List[Dict]
    context: Optional[str]
    answer: Optional[str]
    reflection_score: Optional[float]
    is_relevant: bool
    should_retry: bool
    iteration: int
    messages: Annotated[List[str], add]
    metadata: Dict
