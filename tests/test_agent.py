"""Tests for agent components."""

import pytest
from unittest.mock import Mock, MagicMock
from src.agent.state import AgentState
from src.agent.nodes import AgentNodes
from src.utils.config import Config


class TestAgentNodes:
    """Tests for AgentNodes."""
    
    @pytest.fixture
    def config(self):
        """Create test configuration."""
        return Config()
    
    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        mock = Mock()
        mock.generate = Mock(return_value='{"analysis": "test", "needs_retrieval": true}')
        return mock
    
    @pytest.fixture
    def mock_retriever(self):
        """Create mock retriever."""
        mock = Mock()
        mock.retrieve = Mock(return_value=[
            {'text': 'Test doc', 'score': 0.9, 'source': 'test.txt', 'start': 0, 'end': 100}
        ])
        return mock
    
    @pytest.fixture
    def agent_nodes(self, config, mock_llm_client, mock_retriever):
        """Create agent nodes instance."""
        return AgentNodes(config, mock_llm_client, mock_retriever)
    
    def test_plan_node(self, agent_nodes):
        """Test plan node."""
        state = {
            'query': 'What is renewable energy?',
            'plan': None,
            'needs_retrieval': True,
            'retrieved_docs': [],
            'context': None,
            'answer': None,
            'reflection_score': None,
            'is_relevant': True,
            'should_retry': False,
            'iteration': 0,
            'messages': [],
            'metadata': {}
        }
        
        result = agent_nodes.plan_node(state)
        
        assert 'plan' in result
        assert 'needs_retrieval' in result
        assert 'messages' in result
    
    def test_retrieve_node(self, agent_nodes):
        """Test retrieve node."""
        state = {
            'query': 'What is renewable energy?',
            'plan': 'Test plan',
            'needs_retrieval': True,
            'retrieved_docs': [],
            'context': None,
            'answer': None,
            'reflection_score': None,
            'is_relevant': True,
            'should_retry': False,
            'iteration': 0,
            'messages': [],
            'metadata': {}
        }
        
        result = agent_nodes.retrieve_node(state)
        
        assert 'retrieved_docs' in result
        assert 'context' in result
        assert 'messages' in result
