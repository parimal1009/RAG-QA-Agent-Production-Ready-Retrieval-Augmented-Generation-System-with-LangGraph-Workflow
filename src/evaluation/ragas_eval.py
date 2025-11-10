"""RAGAs evaluation implementation."""

from typing import List, Dict, Optional
import pandas as pd

try:
    from ragas import evaluate
    from ragas.metrics import (
        context_precision,
        context_recall,
        faithfulness,
        answer_relevancy
    )
    from datasets import Dataset
    RAGAS_AVAILABLE = True
except ImportError:
    RAGAS_AVAILABLE = False

from ..utils.logger import setup_logger


logger = setup_logger(__name__)


class RAGASEvaluator:
    """RAGAs-based evaluation for RAG systems."""
    
    def __init__(self):
        """Initialize RAGAs evaluator."""
        if not RAGAS_AVAILABLE:
            logger.warning("RAGAs not available. Install with: pip install ragas")
            self.available = False
        else:
            self.available = True
            logger.info("RAGAs evaluator initialized")
    
    def evaluate_single(
        self,
        question: str,
        answer: str,
        contexts: List[str],
        ground_truth: Optional[str] = None
    ) -> Dict[str, float]:
        """Evaluate a single Q&A pair.
        
        Args:
            question: The question
            answer: Generated answer
            contexts: Retrieved context documents
            ground_truth: Optional ground truth answer
            
        Returns:
            Dictionary of metric scores
        """
        if not self.available:
            logger.warning("RAGAs not available, returning empty metrics")
            return {}
        
        try:
            # Prepare data
            data = {
                'question': [question],
                'answer': [answer],
                'contexts': [contexts],
            }
            
            if ground_truth:
                data['ground_truth'] = [ground_truth]
            
            dataset = Dataset.from_dict(data)
            
            # Select metrics
            metrics = [
                context_precision,
                faithfulness,
                answer_relevancy
            ]
            
            if ground_truth:
                metrics.append(context_recall)
            
            # Evaluate
            result = evaluate(dataset, metrics=metrics)
            
            # Extract scores
            scores = {}
            for metric_name in result.keys():
                if metric_name != 'question' and metric_name != 'answer':
                    scores[metric_name] = float(result[metric_name])
            
            logger.info(f"RAGAs evaluation complete: {scores}")
            return scores
            
        except Exception as e:
            logger.error(f"Error in RAGAs evaluation: {str(e)}")
            return {}
    
    def evaluate_batch(
        self,
        questions: List[str],
        answers: List[str],
        contexts: List[List[str]],
        ground_truths: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """Evaluate multiple Q&A pairs.
        
        Args:
            questions: List of questions
            answers: List of generated answers
            contexts: List of context lists
            ground_truths: Optional list of ground truth answers
            
        Returns:
            DataFrame with evaluation results
        """
        if not self.available:
            logger.warning("RAGAs not available, returning empty DataFrame")
            return pd.DataFrame()
        
        try:
            # Prepare data
            data = {
                'question': questions,
                'answer': answers,
                'contexts': contexts,
            }
            
            if ground_truths:
                data['ground_truth'] = ground_truths
            
            dataset = Dataset.from_dict(data)
            
            # Select metrics
            metrics = [
                context_precision,
                faithfulness,
                answer_relevancy
            ]
            
            if ground_truths:
                metrics.append(context_recall)
            
            # Evaluate
            result = evaluate(dataset, metrics=metrics)
            
            # Convert to DataFrame
            df = result.to_pandas()
            
            logger.info(f"RAGAs batch evaluation complete: {len(df)} samples")
            return df
            
        except Exception as e:
            logger.error(f"Error in RAGAs batch evaluation: {str(e)}")
            return pd.DataFrame()
