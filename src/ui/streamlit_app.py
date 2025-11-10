"""Streamlit UI for the RAG Q&A Agent."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
from src.utils.config import Config
from src.utils.logger import setup_logger
from src.llm.groq_client import GroqClient
from src.retrieval.retriever import RAGRetriever
from src.agent.graph import create_agent_graph


logger = setup_logger(__name__)


# Page configuration
st.set_page_config(
    page_title="RAG Q&A Agent",
    page_icon="🤖",
    layout="wide"
)


@st.cache_resource
def initialize_agent():
    """Initialize the agent components."""
    try:
        config = Config()
        llm_client = GroqClient(config)
        retriever = RAGRetriever(config)
        
        # Try to load existing index
        if not retriever.load_index():
            st.warning("No vector store found. Please load documents first.")
        
        agent_graph = create_agent_graph(config, llm_client, retriever)
        
        return config, llm_client, retriever, agent_graph
    except Exception as e:
        st.error(f"Error initializing agent: {str(e)}")
        return None, None, None, None


def main():
    """Main Streamlit application."""
    st.title("🤖 RAG Q&A Agent")
    st.markdown("Ask questions and get answers powered by RAG and LangGraph")
    
    # Initialize components
    config, llm_client, retriever, agent_graph = initialize_agent()
    
    if agent_graph is None:
        st.error("Failed to initialize agent. Please check your configuration.")
        return
    
    # Sidebar settings
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Retrieval settings
        st.subheader("Retrieval")
        top_k = st.slider("Top K Documents", 1, 10, config.retrieval.top_k)
        
        # LLM settings
        st.subheader("LLM")
        temperature = st.slider("Temperature", 0.0, 1.0, config.llm.temperature, 0.1)
        
        # Agent settings
        st.subheader("Agent")
        enable_reflection = st.checkbox("Enable Reflection", config.agent.enable_reflection)
        
        # Stats
        st.subheader("📊 Statistics")
        if retriever:
            stats = retriever.get_stats()
            st.metric("Documents in Index", stats['num_documents'])
        
        if llm_client:
            token_usage = llm_client.get_token_usage()
            st.metric("Total Tokens Used", token_usage['total_tokens'])
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("💬 Ask a Question")
        
        # Query input
        query = st.text_area(
            "Enter your question:",
            height=100,
            placeholder="What is renewable energy?"
        )
        
        # Submit button
        if st.button("🚀 Get Answer", type="primary"):
            if not query:
                st.warning("Please enter a question")
            else:
                with st.spinner("Processing your question..."):
                    try:
                        # Update config with UI settings
                        config.retrieval.top_k = top_k
                        config.llm.temperature = temperature
                        config.agent.enable_reflection = enable_reflection
                        
                        # Initialize state
                        initial_state = {
                            'query': query,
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
                        
                        # Run agent
                        result = agent_graph.invoke(initial_state)
                        
                        # Display answer
                        st.success("✅ Answer Generated")
                        st.markdown("### Answer")
                        st.write(result['answer'])
                        
                        # Display reflection if enabled
                        if enable_reflection and result.get('reflection_score'):
                            st.markdown("### 🔍 Reflection")
                            col_a, col_b = st.columns(2)
                            with col_a:
                                st.metric("Quality Score", f"{result['reflection_score']:.1f}/10")
                            with col_b:
                                st.metric("Relevant", "✓" if result['is_relevant'] else "✗")
                        
                        # Store in session state
                        if 'history' not in st.session_state:
                            st.session_state.history = []
                        
                        st.session_state.history.append({
                            'query': query,
                            'answer': result['answer'],
                            'retrieved_docs': result.get('retrieved_docs', []),
                            'reflection_score': result.get('reflection_score')
                        })
                        
                    except Exception as e:
                        st.error(f"Error processing question: {str(e)}")
                        logger.error(f"Error in query processing: {str(e)}")
    
    with col2:
        st.header("📚 Retrieved Documents")
        
        # Display retrieved documents from last query
        if 'history' in st.session_state and st.session_state.history:
            last_result = st.session_state.history[-1]
            retrieved_docs = last_result.get('retrieved_docs', [])
            
            if retrieved_docs:
                for i, doc in enumerate(retrieved_docs, 1):
                    with st.expander(f"Document {i} - {doc['source']} (Score: {doc['score']:.3f})"):
                        st.write(doc['text'])
            else:
                st.info("No documents retrieved")
        else:
            st.info("Submit a question to see retrieved documents")
    
    # Conversation history
    st.markdown("---")
    st.header("📜 Conversation History")
    
    if 'history' in st.session_state and st.session_state.history:
        for i, item in enumerate(reversed(st.session_state.history), 1):
            with st.expander(f"Q{len(st.session_state.history) - i + 1}: {item['query'][:100]}..."):
                st.markdown("**Question:**")
                st.write(item['query'])
                st.markdown("**Answer:**")
                st.write(item['answer'])
                if item.get('reflection_score'):
                    st.caption(f"Quality Score: {item['reflection_score']:.1f}/10")
    else:
        st.info("No conversation history yet")
    
    # Clear history button
    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()


if __name__ == "__main__":
    main()
