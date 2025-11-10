"""Evaluation script for the RAG Q&A Agent."""

import json
import argparse
from pathlib import Path
from typing import List, Dict
import pandas as pd

from src.utils.config import Config
from src.utils.logger import setup_logger
from src.llm.groq_client import GroqClient
from src.retrieval.retriever import RAGRetriever
from src.agent.graph import create_agent_graph
from src.evaluation.ragas_eval import RAGASEvaluator
from src.evaluation.metrics import TraditionalMetrics


logger = setup_logger(__name__)


# Sample evaluation dataset
EVAL_DATASET = [
    {
        "question": "What is renewable energy?",
        "ground_truth": "Renewable energy is energy derived from natural sources that are replenished at a higher rate than they are consumed, such as sunlight, wind, water, and geothermal heat."
    },
    {
        "question": "How do solar panels work?",
        "ground_truth": "Solar panels work through photovoltaic cells that convert sunlight into electricity. When photons from sunlight hit the cells, they knock electrons free from atoms, generating a flow of electricity."
    },
    {
        "question": "What are the benefits of wind energy?",
        "ground_truth": "Wind energy benefits include zero emissions during operation, low operating costs, renewable nature, job creation, and the ability to use land for multiple purposes like agriculture."
    },
    {
        "question": "Why is energy storage important for renewables?",
        "ground_truth": "Energy storage is important because renewable sources like solar and wind are intermittent. Storage systems can capture excess energy when generation exceeds demand and release it when demand exceeds generation, ensuring grid stability."
    },
    {
        "question": "How does renewable energy help with climate change?",
        "ground_truth": "Renewable energy helps mitigate climate change by producing little to no greenhouse gas emissions during operation, unlike fossil fuels. Replacing fossil fuel generation with renewables significantly reduces carbon emissions."
    }
]


def run_evaluation(
    config: Config,
    llm_client: GroqClient,
    retriever: RAGRetriever,
    agent_graph,
    dataset: List[Dict],
    output_file: str = "evaluation_results.json"
):
    """Run evaluation on the dataset.
    
    Args:
        config: Application configuration
        llm_client: LLM client instance
        retriever: RAG retriever instance
        agent_graph: Compiled agent graph
        dataset: List of evaluation examples
        output_file: Output file for results
    """
    logger.info(f"Starting evaluation on {len(dataset)} examples")
    
    results = []
    
    # Initialize evaluators
    traditional_metrics = TraditionalMetrics()
    ragas_evaluator = RAGASEvaluator()
    
    for i, example in enumerate(dataset, 1):
        logger.info(f"Evaluating example {i}/{len(dataset)}")
        
        question = example['question']
        ground_truth = example.get('ground_truth')
        
        try:
            # Initialize state
            initial_state = {
                'query': question,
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
            
            answer = result['answer']
            retrieved_docs = result.get('retrieved_docs', [])
            contexts = [doc['text'] for doc in retrieved_docs]
            
            # Calculate metrics
            eval_result = {
                'question': question,
                'answer': answer,
                'ground_truth': ground_truth,
                'num_retrieved_docs': len(retrieved_docs),
                'reflection_score': result.get('reflection_score'),
                'is_relevant': result.get('is_relevant')
            }
            
            # Traditional metrics
            if ground_truth:
                trad_scores = traditional_metrics.evaluate_single(ground_truth, answer)
                eval_result.update(trad_scores)
            
            # RAGAs metrics
            if ragas_evaluator.available and ground_truth:
                ragas_scores = ragas_evaluator.evaluate_single(
                    question=question,
                    answer=answer,
                    contexts=contexts,
                    ground_truth=ground_truth
                )
                eval_result.update(ragas_scores)
            
            results.append(eval_result)
            
            logger.info(f"Example {i} completed successfully")
            
        except Exception as e:
            logger.error(f"Error evaluating example {i}: {str(e)}")
            results.append({
                'question': question,
                'error': str(e)
            })
    
    # Save results
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"Results saved to {output_file}")
    
    # Generate summary
    generate_summary(results)
    
    return results


def generate_summary(results: List[Dict]):
    """Generate and print evaluation summary.
    
    Args:
        results: List of evaluation results
    """
    print("\n" + "="*60)
    print("EVALUATION SUMMARY")
    print("="*60)
    
    # Filter out errors
    valid_results = [r for r in results if 'error' not in r]
    
    print(f"\nTotal examples: {len(results)}")
    print(f"Successful: {len(valid_results)}")
    print(f"Failed: {len(results) - len(valid_results)}")
    
    if not valid_results:
        print("\nNo valid results to summarize")
        return
    
    # Calculate average metrics
    df = pd.DataFrame(valid_results)
    
    print("\n" + "-"*60)
    print("AVERAGE METRICS")
    print("-"*60)
    
    metric_columns = [
        'reflection_score', 'bleu', 'rouge1', 'rouge2', 'rougeL',
        'bertscore_f1', 'context_precision', 'context_recall',
        'faithfulness', 'answer_relevancy'
    ]
    
    for col in metric_columns:
        if col in df.columns:
            avg = df[col].mean()
            if pd.notna(avg):
                print(f"{col:20s}: {avg:.3f}")
    
    print("\n" + "-"*60)
    print("RETRIEVAL STATISTICS")
    print("-"*60)
    
    if 'num_retrieved_docs' in df.columns:
        print(f"Avg docs retrieved: {df['num_retrieved_docs'].mean():.1f}")
    
    if 'is_relevant' in df.columns:
        relevant_count = df['is_relevant'].sum()
        print(f"Relevant answers: {relevant_count}/{len(valid_results)} ({relevant_count/len(valid_results)*100:.1f}%)")
    
    print("\n" + "="*60)


def main():
    """Main evaluation function."""
    parser = argparse.ArgumentParser(description="Evaluate RAG Q&A Agent")
    parser.add_argument(
        '--dataset',
        default=None,
        help='Path to custom evaluation dataset (JSON)'
    )
    parser.add_argument(
        '--output',
        default='evaluation_results.json',
        help='Output file for results'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize components
        logger.info("Initializing components...")
        config = Config()
        llm_client = GroqClient(config)
        retriever = RAGRetriever(config)
        
        # Load index
        if not retriever.load_index():
            logger.error("No vector store found. Please run: python main.py --mode load")
            return
        
        # Create agent
        agent_graph = create_agent_graph(config, llm_client, retriever)
        
        # Load dataset
        if args.dataset:
            with open(args.dataset, 'r') as f:
                dataset = json.load(f)
            logger.info(f"Loaded custom dataset with {len(dataset)} examples")
        else:
            dataset = EVAL_DATASET
            logger.info(f"Using default dataset with {len(dataset)} examples")
        
        # Run evaluation
        results = run_evaluation(
            config,
            llm_client,
            retriever,
            agent_graph,
            dataset,
            args.output
        )
        
        logger.info("Evaluation complete!")
        
    except Exception as e:
        logger.error(f"Evaluation failed: {str(e)}")
        raise


if __name__ == "__main__":
    main()
