"""Main entry point for the RAG Q&A Agent."""

import argparse
from pathlib import Path

from src.utils.config import Config
from src.utils.logger import setup_logger
from src.llm.groq_client import GroqClient
from src.retrieval.retriever import RAGRetriever
from src.agent.graph import create_agent_graph


logger = setup_logger(__name__)


def load_documents(retriever: RAGRetriever, data_dir: str = "./data/raw"):
    """Load documents from data directory.
    
    Args:
        retriever: RAG retriever instance
        data_dir: Directory containing documents
    """
    data_path = Path(data_dir)
    
    if not data_path.exists():
        logger.error(f"Data directory not found: {data_dir}")
        return
    
    # Find all text files
    doc_files = list(data_path.glob("*.txt"))
    
    if not doc_files:
        logger.warning(f"No .txt files found in {data_dir}")
        return
    
    logger.info(f"Found {len(doc_files)} documents")
    
    # Load documents
    retriever.load_documents([str(f) for f in doc_files])
    
    # Save index
    retriever.save_index()
    logger.info("Documents loaded and index saved")


def run_interactive(config: Config, llm_client: GroqClient, retriever: RAGRetriever, agent_graph):
    """Run interactive Q&A session.
    
    Args:
        config: Application configuration
        llm_client: LLM client instance
        retriever: RAG retriever instance
        agent_graph: Compiled agent graph
    """
    print("\n" + "="*60)
    print("RAG Q&A Agent - Interactive Mode")
    print("="*60)
    print("Type 'quit' or 'exit' to stop\n")
    
    while True:
        try:
            query = input("\n🤔 Your question: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye! 👋")
                break
            
            if not query:
                continue
            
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
            print("\n⚙️  Processing...")
            result = agent_graph.invoke(initial_state)
            
            # Display results
            print("\n" + "-"*60)
            print("🤖 Answer:")
            print("-"*60)
            print(result['answer'])
            
            # Display reflection if available
            if result.get('reflection_score'):
                print(f"\n📊 Quality Score: {result['reflection_score']:.1f}/10")
                print(f"✓ Relevant: {result['is_relevant']}")
            
            # Display retrieved documents
            if result.get('retrieved_docs'):
                print(f"\n📚 Retrieved {len(result['retrieved_docs'])} documents")
                for i, doc in enumerate(result['retrieved_docs'][:3], 1):
                    print(f"  {i}. {doc['source']} (score: {doc['score']:.3f})")
            
            print("\n" + "="*60)
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            print(f"\n❌ Error: {str(e)}")


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="RAG Q&A Agent")
    parser.add_argument(
        '--mode',
        choices=['interactive', 'load', 'ui'],
        default='interactive',
        help='Operation mode'
    )
    parser.add_argument(
        '--data-dir',
        default='./data/raw',
        help='Directory containing documents'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize components
        logger.info("Initializing RAG Q&A Agent...")
        config = Config()
        llm_client = GroqClient(config)
        retriever = RAGRetriever(config)
        
        if args.mode == 'load':
            # Load documents mode
            logger.info("Loading documents...")
            load_documents(retriever, args.data_dir)
            logger.info("Documents loaded successfully")
            
        elif args.mode == 'ui':
            # Launch Streamlit UI
            import subprocess
            logger.info("Launching Streamlit UI...")
            subprocess.run([
                'streamlit', 'run',
                'src/ui/streamlit_app.py'
            ])
            
        else:
            # Interactive mode
            # Try to load existing index
            if not retriever.load_index():
                logger.warning("No vector store found. Loading documents...")
                load_documents(retriever, args.data_dir)
            
            # Create agent graph
            agent_graph = create_agent_graph(config, llm_client, retriever)
            
            # Run interactive session
            run_interactive(config, llm_client, retriever, agent_graph)
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        raise


if __name__ == "__main__":
    main()
