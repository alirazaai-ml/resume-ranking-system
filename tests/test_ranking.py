"""
Unit Tests for Ranking Module.
"""

import pytest
import numpy as np
from src.ranking import RankingEngine, ScoreFormatter


class TestRankingEngine:
    """Test cases for RankingEngine class."""

    def test_calculate_cosine_similarity(self):
        """Test cosine similarity calculation."""
        engine = RankingEngine()
        # Create dummy vectors
        job_vector = np.array([[0.5, 0.3, 0.2]])
        resume_vectors = np.array([
            [0.4, 0.3, 0.3],
            [0.6, 0.2, 0.2]
        ])
        similarities = engine.calculate_cosine_similarity(job_vector, resume_vectors)
        assert len(similarities) == 2
        assert all(0 <= s <= 1 for s in similarities)

    def test_rank_resumes(self):
        """Test resume ranking."""
        engine = RankingEngine()
        resume_names = ["resume1.pdf", "resume2.pdf", "resume3.pdf"]
        scores = np.array([0.8, 0.6, 0.9])
        
        rankings = engine.rank_resumes(resume_names, scores)
        assert len(rankings) == 3
        assert rankings[0][2] == 0.9  # Highest score first
        assert rankings[0][1] == "resume3.pdf"

    def test_get_top_k(self):
        """Test getting top K results."""
        engine = RankingEngine()
        resume_names = ["r1", "r2", "r3", "r4", "r5"]
        scores = np.array([0.5, 0.7, 0.8, 0.6, 0.9])
        
        engine.rank_resumes(resume_names, scores)
        top_3 = engine.get_top_k(3)
        assert len(top_3) == 3

    def test_score_formatter(self):
        """Test score formatting."""
        result = ScoreFormatter.to_percentage(0.85)
        assert result == "85.00%"
        
        result2 = ScoreFormatter.format_score(0.85, "percentage")
        assert "85" in result2
