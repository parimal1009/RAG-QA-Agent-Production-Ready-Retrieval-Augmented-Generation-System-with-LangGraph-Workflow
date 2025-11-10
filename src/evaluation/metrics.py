"""Traditional evaluation metrics (BLEU, ROUGE, BERTScore)."""

from typing import Dict, List
import numpy as np

try:
    from rouge_score import rouge_scorer
    ROUGE_AVAILABLE = True
except ImportError:
    ROUGE_AVAILABLE = False

try:
    from bert_score import score as bert_score
    BERTSCORE_AVAILABLE = True
except ImportError:
    BERTSCORE_AVAILABLE = False

try:
    import nltk
    from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
    BLEU_AVAILABLE = True
except ImportError:
    BLEU_AVAILABLE = False

from ..utils.logger import setup_logger


logger = setup_logger(__name__)


class TraditionalMetrics:
    """Traditional NLP metrics for evaluation."""
    
    def __init__(self):
        """Initialize traditional metrics."""
        self.rouge_available = ROUGE_AVAILABLE
        self.bertscore_available = BERTSCORE_AVAILABLE
        self.bleu_available = BLEU_AVAILABLE
        
        if self.rouge_available:
            self.rouge_scorer = rouge_scorer.RougeScorer(
                ['rouge1', 'rouge2', 'rougeL'],
                use_stemmer=True
            )
        
        if self.bleu_available:
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                logger.info("Downloading NLTK punkt tokenizer")
                nltk.download('punkt', quiet=True)
        
        logger.info(f"Traditional metrics initialized (ROUGE: {self.rouge_available}, "
                   f"BLEU: {self.bleu_available}, BERTScore: {self.bertscore_available})")
    
    def calculate_bleu(self, reference: str, candidate: str) -> float:
        """Calculate BLEU score.
        
        Args:
            reference: Reference text
            candidate: Candidate text
            
        Returns:
            BLEU score
        """
        if not self.bleu_available:
            logger.warning("BLEU not available")
            return 0.0
        
        try:
            # Tokenize
            reference_tokens = reference.lower().split()
            candidate_tokens = candidate.lower().split()
            
            # Calculate BLEU with smoothing
            smoothing = SmoothingFunction().method1
            score = sentence_bleu(
                [reference_tokens],
                candidate_tokens,
                smoothing_function=smoothing
            )
            
            return float(score)
            
        except Exception as e:
            logger.error(f"Error calculating BLEU: {str(e)}")
            return 0.0
    
    def calculate_rouge(self, reference: str, candidate: str) -> Dict[str, float]:
        """Calculate ROUGE scores.
        
        Args:
            reference: Reference text
            candidate: Candidate text
            
        Returns:
            Dictionary of ROUGE scores
        """
        if not self.rouge_available:
            logger.warning("ROUGE not available")
            return {}
        
        try:
            scores = self.rouge_scorer.score(reference, candidate)
            
            return {
                'rouge1': scores['rouge1'].fmeasure,
                'rouge2': scores['rouge2'].fmeasure,
                'rougeL': scores['rougeL'].fmeasure
            }
            
        except Exception as e:
            logger.error(f"Error calculating ROUGE: {str(e)}")
            return {}
    
    def calculate_bertscore(
        self,
        references: List[str],
        candidates: List[str],
        lang: str = "en"
    ) -> Dict[str, float]:
        """Calculate BERTScore.
        
        Args:
            references: List of reference texts
            candidates: List of candidate texts
            lang: Language code
            
        Returns:
            Dictionary with precision, recall, and F1 scores
        """
        if not self.bertscore_available:
            logger.warning("BERTScore not available")
            return {}
        
        try:
            P, R, F1 = bert_score(
                candidates,
                references,
                lang=lang,
                verbose=False
            )
            
            return {
                'bertscore_precision': float(P.mean()),
                'bertscore_recall': float(R.mean()),
                'bertscore_f1': float(F1.mean())
            }
            
        except Exception as e:
            logger.error(f"Error calculating BERTScore: {str(e)}")
            return {}
    
    def evaluate_single(
        self,
        reference: str,
        candidate: str
    ) -> Dict[str, float]:
        """Evaluate a single answer against reference.
        
        Args:
            reference: Reference answer
            candidate: Generated answer
            
        Returns:
            Dictionary of all metric scores
        """
        metrics = {}
        
        # BLEU
        if self.bleu_available:
            metrics['bleu'] = self.calculate_bleu(reference, candidate)
        
        # ROUGE
        if self.rouge_available:
            rouge_scores = self.calculate_rouge(reference, candidate)
            metrics.update(rouge_scores)
        
        # BERTScore
        if self.bertscore_available:
            bert_scores = self.calculate_bertscore([reference], [candidate])
            metrics.update(bert_scores)
        
        logger.info(f"Traditional metrics calculated: {list(metrics.keys())}")
        return metrics
    
    def evaluate_batch(
        self,
        references: List[str],
        candidates: List[str]
    ) -> Dict[str, List[float]]:
        """Evaluate multiple answers.
        
        Args:
            references: List of reference answers
            candidates: List of generated answers
            
        Returns:
            Dictionary of metric lists
        """
        results = {
            'bleu': [],
            'rouge1': [],
            'rouge2': [],
            'rougeL': []
        }
        
        for ref, cand in zip(references, candidates):
            # BLEU
            if self.bleu_available:
                results['bleu'].append(self.calculate_bleu(ref, cand))
            
            # ROUGE
            if self.rouge_available:
                rouge_scores = self.calculate_rouge(ref, cand)
                results['rouge1'].append(rouge_scores.get('rouge1', 0.0))
                results['rouge2'].append(rouge_scores.get('rouge2', 0.0))
                results['rougeL'].append(rouge_scores.get('rougeL', 0.0))
        
        # BERTScore (batch)
        if self.bertscore_available:
            bert_scores = self.calculate_bertscore(references, candidates)
            results['bertscore_f1'] = [bert_scores.get('bertscore_f1', 0.0)] * len(references)
        
        logger.info(f"Batch evaluation complete: {len(references)} samples")
        return results
