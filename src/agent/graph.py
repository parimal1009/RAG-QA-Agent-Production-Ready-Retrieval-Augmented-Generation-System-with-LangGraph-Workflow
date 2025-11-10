"""LangGraph workflow definition."""

from typing import Literal

from langgraph.graph import StateGraph, END

from ..llm.groq_client import GroqClient
from ..retrieval.retriever import RAGRetriever
from ..utils.config import Config
from ..utils.logger import setup_logger
from .nodes import AgentNodes
from .state import AgentState


logger = setup_logger(__name__)


def create_agent_graph(config: Config, llm_client: GroqClient, retriever: RAGRetriever):
    """Create the LangGraph workflow for the RAG agent.
    
    Args:
        config: Application configuration
        llm_client: LLM client instance
        retriever: RAG retriever instance
        
    Returns:
        Compiled LangGraph workflow
    """
    # Initialize nodes
    nodes = AgentNodes(config, llm_client, retriever)
    
    # Create graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("plan", nodes.plan_node)
    workflow.add_node("retrieve", nodes.retrieve_node)
    workflow.add_node("answer", nodes.answer_node)
    workflow.add_node("reflect", nodes.reflect_node)
    
    # Define routing logic
    def should_retrieve(state: AgentState) -> Literal["retrieve", "answer"]:
        """Determine if retrieval is needed."""
        if state.get('needs_retrieval', True):
            return "retrieve"
        return "answer"
    
    def should_reflect(state: AgentState) -> Literal["reflect", "end"]:
        """Determine if reflection is enabled."""
        if config.agent.enable_reflection:
            return "reflect"
        return "end"
    
    def should_retry(state: AgentState) -> Literal["retrieve", "end"]:
        """Determine if retry is needed based on reflection."""
        if state.get('should_retry', False):
            return "retrieve"
        return "end"
    
    # Set entry point
    workflow.set_entry_point("plan")
    
    # Add edges
    workflow.add_conditional_edges(
        "plan",
        should_retrieve,
        {
            "retrieve": "retrieve",
            "answer": "answer"
        }
    )
    
    workflow.add_edge("retrieve", "answer")
    
    workflow.add_conditional_edges(
        "answer",
        should_reflect,
        {
            "reflect": "reflect",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "reflect",
        should_retry,
        {
            "retrieve": "retrieve",
            "end": END
        }
    )
    
    # Compile graph
    app = workflow.compile()
    
    logger.info("LangGraph workflow created successfully")
    
    return app
