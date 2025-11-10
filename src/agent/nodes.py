"""Individual node implementations for the agent workflow."""

import json
from typing import Dict

from ..llm.groq_client import GroqClient
from ..retrieval.retriever import RAGRetriever
from ..utils.config import Config
from ..utils.logger import setup_logger
from .state import AgentState


logger = setup_logger(__name__)


class AgentNodes:
    """Implementation of agent workflow nodes."""
    
    def __init__(self, config: Config, llm_client: GroqClient, retriever: RAGRetriever):
        """Initialize agent nodes.
        
        Args:
            config: Application configuration
            llm_client: LLM client instance
            retriever: RAG retriever instance
        """
        self.config = config
        self.llm_client = llm_client
        self.retriever = retriever
        
        logger.info("Agent nodes initialized")
    
    def plan_node(self, state: AgentState) -> Dict:
        """Node 1: Plan - Analyze query and determine retrieval needs.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state dictionary
        """
        logger.info("=== PLAN NODE ===")
        query = state['query']
        
        # Create planning prompt
        system_prompt = """You are a query analyzer. Analyze the user query and determine:
1. What information is being requested
2. Whether document retrieval is needed to answer this query
3. Key entities or concepts to search for

Respond in JSON format:
{
    "analysis": "brief analysis of the query",
    "needs_retrieval": true/false,
    "key_concepts": ["concept1", "concept2"]
}"""
        
        prompt = f"Query: {query}\n\nAnalyze this query."
        
        try:
            response = self.llm_client.generate(prompt, system_prompt)
            
            # Parse response
            try:
                plan_data = json.loads(response)
            except json.JSONDecodeError:
                # Fallback: assume retrieval is needed
                plan_data = {
                    "analysis": response,
                    "needs_retrieval": True,
                    "key_concepts": []
                }
            
            needs_retrieval = plan_data.get('needs_retrieval', True)
            
            logger.info(f"Planning step: Query analysis complete. Needs retrieval: {needs_retrieval}")
            
            return {
                'plan': response,
                'needs_retrieval': needs_retrieval,
                'messages': [f"Planning: Analyzed query, needs_retrieval={needs_retrieval}"]
            }
            
        except Exception as e:
            logger.error(f"Error in plan node: {str(e)}")
            return {
                'plan': f"Error in planning: {str(e)}",
                'needs_retrieval': True,
                'messages': [f"Planning: Error occurred, defaulting to retrieval"]
            }
    
    def retrieve_node(self, state: AgentState) -> Dict:
        """Node 2: Retrieve - Fetch relevant documents.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state dictionary
        """
        logger.info("=== RETRIEVE NODE ===")
        query = state['query']
        
        try:
            # Retrieve documents
            retrieved_docs = self.retriever.retrieve(query)
            
            # Format context
            context_parts = []
            for i, doc in enumerate(retrieved_docs, 1):
                context_parts.append(
                    f"[Document {i}] (Source: {doc['source']}, Score: {doc['score']:.3f})\n{doc['text']}"
                )
            
            context = "\n\n".join(context_parts)
            
            logger.info(f"Retrieved {len(retrieved_docs)} documents with relevance scores")
            
            return {
                'retrieved_docs': retrieved_docs,
                'context': context,
                'messages': [f"Retrieval: Retrieved {len(retrieved_docs)} documents"]
            }
            
        except Exception as e:
            logger.error(f"Error in retrieve node: {str(e)}")
            return {
                'retrieved_docs': [],
                'context': "",
                'messages': [f"Retrieval: Error occurred - {str(e)}"]
            }
    
    def answer_node(self, state: AgentState) -> Dict:
        """Node 3: Answer - Generate answer using LLM.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state dictionary
        """
        logger.info("=== ANSWER NODE ===")
        query = state['query']
        context = state.get('context', '')
        
        # Create answer prompt
        if context:
            system_prompt = """You are a helpful AI assistant. Answer the user's question based on the provided context.
Include citations to the source documents when relevant.
If the context doesn't contain enough information, say so clearly."""
            
            prompt = f"""Context:
{context}

Question: {query}

Provide a clear, accurate answer based on the context above. Include source citations where appropriate."""
        else:
            system_prompt = "You are a helpful AI assistant. Answer the user's question to the best of your ability."
            prompt = query
        
        try:
            answer = self.llm_client.generate(prompt, system_prompt)
            
            logger.info("Generated answer using LLM")
            
            return {
                'answer': answer,
                'messages': [f"Answer: Generated response ({len(answer)} chars)"]
            }
            
        except Exception as e:
            logger.error(f"Error in answer node: {str(e)}")
            return {
                'answer': f"Error generating answer: {str(e)}",
                'messages': [f"Answer: Error occurred - {str(e)}"]
            }
    
    def reflect_node(self, state: AgentState) -> Dict:
        """Node 4: Reflect - Evaluate answer quality.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state dictionary
        """
        logger.info("=== REFLECT NODE ===")
        query = state['query']
        answer = state.get('answer', '')
        context = state.get('context', '')
        
        # Create reflection prompt
        system_prompt = """You are an answer quality evaluator. Evaluate the answer based on:
1. Relevance to the question
2. Use of provided context
3. Completeness
4. Accuracy

Respond in JSON format:
{
    "score": <number 0-10>,
    "is_relevant": <true/false>,
    "reasoning": "brief explanation",
    "needs_improvement": <true/false>
}"""
        
        prompt = f"""Question: {query}

Context Available: {"Yes" if context else "No"}

Answer: {answer}

Evaluate this answer."""
        
        try:
            response = self.llm_client.generate(prompt, system_prompt)
            
            # Parse response
            try:
                reflection_data = json.loads(response)
                score = float(reflection_data.get('score', 7.0))
                is_relevant = reflection_data.get('is_relevant', True)
                needs_improvement = reflection_data.get('needs_improvement', False)
            except (json.JSONDecodeError, ValueError):
                # Fallback
                score = 7.0
                is_relevant = True
                needs_improvement = False
            
            # Determine if retry is needed
            should_retry = (
                needs_improvement and 
                score < self.config.agent.reflection_threshold and
                state['iteration'] < self.config.agent.max_iterations
            )
            
            logger.info(f"Reflection score: {score}/10, Relevant: {is_relevant}")
            
            return {
                'reflection_score': score,
                'is_relevant': is_relevant,
                'should_retry': should_retry,
                'messages': [f"Reflection: Score={score:.1f}, Relevant={is_relevant}, Retry={should_retry}"]
            }
            
        except Exception as e:
            logger.error(f"Error in reflect node: {str(e)}")
            return {
                'reflection_score': 7.0,
                'is_relevant': True,
                'should_retry': False,
                'messages': [f"Reflection: Error occurred - {str(e)}"]
            }
