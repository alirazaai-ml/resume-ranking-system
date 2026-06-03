"""
Ranking Engine Module.

Handles cosine similarity calculation and resume ranking.
"""

import logging
from typing import Dict, List, Tuple, Optional
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from .config import MIN_SCORE_THRESHOLD

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RankingEngine:
    """
    Ranking engine for calculating similarity scores and ranking resumes.
    """

    def __init__(self):
        """Initialize the ranking engine."""
        self.scores = {}
        self.rankings = []

    @staticmethod
    def calculate_cosine_similarity(
        job_vector: np.ndarray,
        resume_vectors: np.ndarray
    ) -> np.ndarray:
        """
        Calculate cosine similarity between job description and resumes.
        
        Args:
            job_vector: TF-IDF vector of job description
            resume_vectors: TF-IDF vectors of resumes (n_resumes x n_features)
            
        Returns:
            Array of similarity scores
        """
        try:
            # Reshape job_vector if needed
            if hasattr(job_vector, 'toarray'):
                job_vector = job_vector.toarray()
            if hasattr(resume_vectors, 'toarray'):
                resume_vectors = resume_vectors.toarray()

            # Ensure correct shapes
            if job_vector.ndim == 1:
                job_vector = job_vector.reshape(1, -1)
            if resume_vectors.ndim == 1:
                resume_vectors = resume_vectors.reshape(1, -1)

            # Calculate cosine similarity
            similarities = cosine_similarity(job_vector, resume_vectors)[0]

            logger.info(f"Calculated similarity for {len(similarities)} resumes")
            logger.info(f"Score range: [{similarities.min():.4f}, {similarities.max():.4f}]")

            return similarities

        except Exception as e:
            logger.error(f"Error calculating cosine similarity: {str(e)}")
            raise

    def rank_resumes(
        self,
        resume_names: List[str],
        similarity_scores: np.ndarray,
        min_score: float = MIN_SCORE_THRESHOLD
    ) -> List[Tuple[int, str, float]]:
        """
        Rank resumes based on similarity scores.
        
        Args:
            resume_names: List of resume names
            similarity_scores: Array of similarity scores
            min_score: Minimum score threshold for inclusion
            
        Returns:
            List of (rank, resume_name, score) tuples sorted by score
        """
        if len(resume_names) != len(similarity_scores):
            raise ValueError("Mismatch between resume names and scores")

        # Create score dictionary
        self.scores = {
            name: float(score)
            for name, score in zip(resume_names, similarity_scores)
        }

        # Sort by score (descending)
        sorted_scores = sorted(
            self.scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        # Filter by minimum score and create rankings
        self.rankings = [
            (rank + 1, name, score)
            for rank, (name, score) in enumerate(sorted_scores)
            if score >= min_score
        ]

        logger.info(f"Ranked {len(self.rankings)} resumes (threshold: {min_score})")

        return self.rankings

    def get_top_k(self, k: int) -> List[Tuple[int, str, float]]:
        """
        Get top K ranked resumes.
        
        Args:
            k: Number of top resumes to return
            
        Returns:
            List of (rank, resume_name, score) tuples
        """
        return self.rankings[:k]

    def get_score_statistics(self) -> Dict[str, float]:
        """
        Calculate statistics for similarity scores.
        
        Returns:
            Dictionary with min, max, mean, median, std scores
        """
        if not self.scores:
            return {}

        scores = np.array(list(self.scores.values()))

        stats = {
            "min": float(np.min(scores)),
            "max": float(np.max(scores)),
            "mean": float(np.mean(scores)),
            "median": float(np.median(scores)),
            "std": float(np.std(scores)),
            "total_resumes": len(scores),
            "top_5_average": float(np.mean(scores[:5])) if len(scores) >= 5 else float(np.mean(scores)),
        }

        return stats

    def get_score_distribution(self, bins: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """
        Get score distribution for visualization.
        
        Args:
            bins: Number of bins for histogram
            
        Returns:
            Tuple of (histogram_values, bin_edges)
        """
        if not self.scores:
            return np.array([]), np.array([])

        scores = np.array(list(self.scores.values()))
        hist, bin_edges = np.histogram(scores, bins=bins)

        return hist, bin_edges

    def get_score_percentile(self, score: float) -> float:
        """
        Calculate percentile rank for a score.
        
        Args:
            score: Score to calculate percentile for
            
        Returns:
            Percentile rank (0-100)
        """
        if not self.scores:
            return 0.0

        scores = np.array(list(self.scores.values()))
        percentile = (np.sum(scores <= score) / len(scores)) * 100

        return float(percentile)

    def reset(self):
        """Reset the ranking engine state."""
        self.scores = {}
        self.rankings = []
        logger.info("Ranking engine reset")


class ScoreFormatter:
    """Utility class for formatting scores."""

    @staticmethod
    def to_percentage(score: float, decimals: int = 2) -> str:
        """
        Convert score to percentage string.
        
        Args:
            score: Score value (0-1)
            decimals: Number of decimal places
            
        Returns:
            Formatted percentage string
        """
        return f"{score * 100:.{decimals}f}%"

    @staticmethod
    def format_score(score: float, format_type: str = "percentage") -> str:
        """
        Format score based on type.
        
        Args:
            score: Score value
            format_type: Type of formatting ("percentage", "decimal", "float")
            
        Returns:
            Formatted score string
        """
        if format_type == "percentage":
            return ScoreFormatter.to_percentage(score)
        elif format_type == "decimal":
            return f"{score:.4f}"
        else:
            return str(score)
