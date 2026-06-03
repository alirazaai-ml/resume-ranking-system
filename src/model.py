"""
Resume Screener Model Module.

Orchestrates the resume screening pipeline.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime

from .parser import ResumeParser
from .preprocessing import TextPreprocessor
from .feature_engineering import FeatureEngineer
from .ranking import RankingEngine, ScoreFormatter
from .config import (
    DEFAULT_RESUME_FOLDER,
    DEFAULT_JOB_DESCRIPTION_FOLDER,
    MIN_SCORE_THRESHOLD,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResumeScraper:
    """
    Main orchestration class for resume screening.
    
    Coordinates parsing, preprocessing, feature engineering, and ranking.
    """

    def __init__(self):
        """Initialize the resume scraper."""
        self.parser = ResumeParser()
        self.preprocessor = TextPreprocessor()
        self.feature_engineer = FeatureEngineer()
        self.ranking_engine = RankingEngine()

        self.raw_resumes: Dict[str, str] = {}
        self.raw_job_description: str = ""
        self.preprocessed_resumes: Dict[str, str] = {}
        self.preprocessed_job_description: str = ""
        self.rankings: List[Tuple[int, str, float]] = []
        self.metadata: Dict = {}

    def load_resumes_from_folder(self, folder_path: Optional[Path] = None) -> bool:
        """
        Load resumes from folder.
        
        Args:
            folder_path: Path to resume folder (uses default if None)
            
        Returns:
            True if resumes loaded successfully, False otherwise
        """
        if folder_path is None:
            folder_path = DEFAULT_RESUME_FOLDER

        logger.info(f"Loading resumes from: {folder_path}")

        try:
            self.raw_resumes = self.parser.parse_resumes_from_folder(folder_path)

            if not self.raw_resumes:
                logger.warning(f"No resumes found in {folder_path}")
                return False

            logger.info(f"Successfully loaded {len(self.raw_resumes)} resumes")
            return True

        except Exception as e:
            logger.error(f"Error loading resumes: {str(e)}")
            return False

    def load_job_description_from_file(self, file_path: Optional[Path] = None) -> bool:
        """
        Load job description from file.
        
        Args:
            file_path: Path to job description file (uses default if None)
            
        Returns:
            True if job description loaded successfully, False otherwise
        """
        if file_path is None:
            file_path = DEFAULT_JOB_DESCRIPTION_FOLDER / "job.txt"

        logger.info(f"Loading job description from: {file_path}")

        try:
            text = self.parser.parse_job_description(file_path)

            if not text:
                logger.warning(f"Failed to load job description from {file_path}")
                return False

            self.raw_job_description = text
            logger.info(f"Successfully loaded job description ({len(text)} characters)")
            return True

        except Exception as e:
            logger.error(f"Error loading job description: {str(e)}")
            return False

    def load_resumes_from_dict(self, resumes: Dict[str, str]) -> None:
        """
        Load resumes from dictionary.
        
        Args:
            resumes: Dictionary with resume names and texts
        """
        self.raw_resumes = resumes
        logger.info(f"Loaded {len(resumes)} resumes from dictionary")

    def load_job_description_from_text(self, text: str) -> None:
        """
        Load job description from text string.
        
        Args:
            text: Job description text
        """
        self.raw_job_description = text
        logger.info(f"Loaded job description ({len(text)} characters)")

    def preprocess_texts(self) -> bool:
        """
        Preprocess all loaded texts.
        
        Returns:
            True if preprocessing successful, False otherwise
        """
        if not self.raw_resumes or not self.raw_job_description:
            logger.error("No resumes or job description loaded")
            return False

        try:
            logger.info("Starting text preprocessing...")

            # Preprocess job description
            self.preprocessed_job_description = self.preprocessor.preprocess(
                self.raw_job_description
            )

            # Preprocess resumes
            self.preprocessed_resumes = self.preprocessor.preprocess_batch(
                self.raw_resumes
            )

            logger.info("Preprocessing completed successfully")
            return True

        except Exception as e:
            logger.error(f"Error during preprocessing: {str(e)}")
            return False

    def screen_resumes(self, top_k: int = 10, min_score: float = MIN_SCORE_THRESHOLD) -> bool:
        """
        Run the complete resume screening pipeline.
        
        Args:
            top_k: Number of top candidates to return
            min_score: Minimum score threshold
            
        Returns:
            True if screening successful, False otherwise
        """
        if not self.raw_resumes or not self.raw_job_description:
            logger.error("No resumes or job description loaded")
            return False

        try:
            logger.info("Starting resume screening pipeline...")

            # Preprocess texts
            if not self.preprocess_texts():
                return False

            # Feature engineering
            logger.info("Performing feature engineering...")
            self.feature_engineer.build_vectorizer()
            job_vector, resume_vectors, feature_names = self.feature_engineer.fit_transform(
                self.preprocessed_job_description,
                self.preprocessed_resumes
            )

            # Calculate similarity scores
            logger.info("Calculating similarity scores...")
            similarity_scores = self.ranking_engine.calculate_cosine_similarity(
                job_vector,
                resume_vectors
            )

            # Rank resumes
            logger.info("Ranking resumes...")
            resume_names = list(self.raw_resumes.keys())
            self.rankings = self.ranking_engine.rank_resumes(
                resume_names,
                similarity_scores,
                min_score=min_score
            )

            # Collect metadata
            self.metadata = {
                "timestamp": datetime.now().isoformat(),
                "total_resumes": len(self.raw_resumes),
                "top_k": top_k,
                "min_score": min_score,
                "statistics": self.ranking_engine.get_score_statistics(),
            }

            logger.info(f"Resume screening completed. Top {min(top_k, len(self.rankings))} results ready.")
            return True

        except Exception as e:
            logger.error(f"Error during resume screening: {str(e)}")
            return False

    def get_top_k_results(self, k: int) -> List[Tuple[int, str, float]]:
        """
        Get top K ranked results.
        
        Args:
            k: Number of results to return
            
        Returns:
            List of (rank, resume_name, score) tuples
        """
        return self.ranking_engine.get_top_k(k)

    def get_detailed_result(self, resume_name: str, top_keywords: int = 15) -> Dict:
        """
        Get detailed information for a specific resume.
        
        Args:
            resume_name: Name of the resume
            top_keywords: Number of top keywords to extract
            
        Returns:
            Dictionary with detailed result information
        """
        # Find resume in rankings
        ranking_info = None
        for rank, name, score in self.rankings:
            if name == resume_name:
                ranking_info = (rank, name, score)
                break

        if not ranking_info:
            return {}

        rank, name, score = ranking_info

        # Get resume vector and text
        resume_index = list(self.raw_resumes.keys()).index(resume_name)
        resume_vector = self.feature_engineer.resume_vectors[resume_index]
        raw_text = self.raw_resumes[resume_name]

        # Get matched keywords
        top_features = self.feature_engineer.get_top_features(
            self.feature_engineer.job_description_vector,
            n=top_keywords
        )
        keyword_names = [name for name, _ in top_features]

        matched_keywords = self.feature_engineer.get_matched_keywords(
            raw_text,
            keyword_names
        )

        # Get text snippets
        snippets = self.feature_engineer.extract_snippets(
            raw_text,
            list(matched_keywords.keys())
        )

        # Get feature contribution
        contributing_features = self.feature_engineer.get_feature_contribution(
            resume_vector,
            self.feature_engineer.job_description_vector,
            top_n=10
        )

        result = {
            "rank": rank,
            "resume_name": resume_name,
            "score": score,
            "score_percentage": ScoreFormatter.to_percentage(score),
            "matched_keywords": matched_keywords,
            "matched_count": len(matched_keywords),
            "total_keyword_occurrences": sum(matched_keywords.values()),
            "contributing_features": contributing_features,
            "snippets": snippets,
            "raw_text": raw_text,
        }

        return result

    def get_statistics(self) -> Dict:
        """
        Get screening statistics.
        
        Returns:
            Dictionary with statistics
        """
        return self.metadata.get("statistics", {})

    def reset(self) -> None:
        """Reset all internal state."""
        self.raw_resumes = {}
        self.raw_job_description = ""
        self.preprocessed_resumes = {}
        self.preprocessed_job_description = ""
        self.rankings = []
        self.metadata = {}
        self.parser = ResumeParser()
        self.preprocessor = TextPreprocessor()
        self.feature_engineer = FeatureEngineer()
        self.ranking_engine = RankingEngine()
        logger.info("Resume scraper reset")
