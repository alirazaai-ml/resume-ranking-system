"""
Feature Engineering Module.

Handles TF-IDF vectorization and feature extraction from text.
"""

import logging
from typing import Dict, List, Tuple, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .config import (
    TFIDF_MAX_FEATURES,
    TFIDF_NGRAM_RANGE,
    TFIDF_MIN_DF,
    TFIDF_MAX_DF,
    TFIDF_LOWERCASE,
    TFIDF_STOP_WORDS,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureEngineer:
    """
    Feature engineering for resume screening using TF-IDF vectorization.
    """

    def __init__(self):
        """Initialize the feature engineer with TF-IDF vectorizer."""
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.job_description_vector = None
        self.resume_vectors = None
        self.feature_names = None
        self.processed_texts = {}

    def build_vectorizer(self) -> TfidfVectorizer:
        """
        Build and configure the TF-IDF vectorizer.
        
        Returns:
            Configured TfidfVectorizer instance
        """
        self.vectorizer = TfidfVectorizer(
            max_features=TFIDF_MAX_FEATURES,
            ngram_range=TFIDF_NGRAM_RANGE,
            min_df=TFIDF_MIN_DF,
            max_df=TFIDF_MAX_DF,
            lowercase=TFIDF_LOWERCASE,
            stop_words=TFIDF_STOP_WORDS,
        )

        logger.info("TF-IDF Vectorizer initialized with configuration:")
        logger.info(f"  - Max features: {TFIDF_MAX_FEATURES}")
        logger.info(f"  - N-gram range: {TFIDF_NGRAM_RANGE}")
        logger.info(f"  - Min DF: {TFIDF_MIN_DF}, Max DF: {TFIDF_MAX_DF}")

        return self.vectorizer

    def fit_transform(
        self,
        job_description: str,
        resumes: Dict[str, str]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, int]]:
        """
        Fit vectorizer on all texts and transform them.
        
        Args:
            job_description: Job description text
            resumes: Dictionary with resume names and texts
            
        Returns:
            Tuple of (job_vector, resume_vectors, feature_names_dict)
        """
        if not self.vectorizer:
            self.build_vectorizer()

        # Combine job description and resumes for fitting
        all_texts = [job_description] + list(resumes.values())
        text_names = ["job_description"] + list(resumes.keys())

        try:
            # Fit and transform all texts
            tfidf_matrix = self.vectorizer.fit_transform(all_texts)

            # Extract feature names
            feature_names = self.vectorizer.get_feature_names_out()
            self.feature_names = {i: name for i, name in enumerate(feature_names)}

            # Split job description and resumes
            self.job_description_vector = tfidf_matrix[0]
            self.resume_vectors = tfidf_matrix[1:]

            logger.info(f"Vectorization complete:")
            logger.info(f"  - Total features: {len(feature_names)}")
            logger.info(f"  - Job description shape: {self.job_description_vector.shape}")
            logger.info(f"  - Resumes shape: {self.resume_vectors.shape}")

            return (
                self.job_description_vector,
                self.resume_vectors,
                self.feature_names
            )

        except Exception as e:
            logger.error(f"Error during vectorization: {str(e)}")
            raise

    def get_top_features(
        self,
        vector: np.ndarray,
        n: int = 20
    ) -> List[Tuple[str, float]]:
        """
        Extract top N features from a TF-IDF vector.
        
        Args:
            vector: TF-IDF vector
            n: Number of top features to extract
            
        Returns:
            List of (feature_name, score) tuples sorted by score
        """
        if self.feature_names is None:
            logger.warning("Feature names not available")
            return []

        # Convert sparse matrix to dense if needed
        if hasattr(vector, 'toarray'):
            vector = vector.toarray().flatten()

        # Get top indices
        top_indices = np.argsort(vector)[-n:][::-1]

        # Build results
        top_features = [
            (self.feature_names[idx], vector[idx])
            for idx in top_indices
            if vector[idx] > 0
        ]

        return top_features

    def get_feature_contribution(
        self,
        resume_vector: np.ndarray,
        job_vector: np.ndarray,
        top_n: int = 15
    ) -> List[Tuple[str, float]]:
        """
        Get features that contribute most to similarity between job and resume.
        
        Args:
            resume_vector: Resume TF-IDF vector
            job_vector: Job description TF-IDF vector
            top_n: Number of top contributing features
            
        Returns:
            List of (feature_name, contribution_score) tuples
        """
        if self.feature_names is None:
            return []

        # Convert sparse matrices to dense
        if hasattr(resume_vector, 'toarray'):
            resume_vector = resume_vector.toarray().flatten()
        if hasattr(job_vector, 'toarray'):
            job_vector = job_vector.toarray().flatten()

        # Calculate contribution as element-wise product
        contribution = resume_vector * job_vector

        # Get top indices
        top_indices = np.argsort(contribution)[-top_n:][::-1]

        # Build results
        features = [
            (self.feature_names[idx], contribution[idx])
            for idx in top_indices
            if contribution[idx] > 0
        ]

        return features

    def get_matched_keywords(
        self,
        resume_text: str,
        keywords: List[str]
    ) -> Dict[str, int]:
        """
        Count keyword occurrences in resume text.
        
        Args:
            resume_text: Resume text
            keywords: List of keywords to search for
            
        Returns:
            Dictionary with keyword counts
        """
        resume_lower = resume_text.lower()
        keyword_counts = {}

        for keyword in keywords:
            keyword_lower = keyword.lower()
            count = resume_lower.count(keyword_lower)
            if count > 0:
                keyword_counts[keyword] = count

        return keyword_counts

    def extract_snippets(
        self,
        text: str,
        keywords: List[str],
        context_length: int = 100
    ) -> List[str]:
        """
        Extract text snippets containing keywords.
        
        Args:
            text: Full text
            keywords: Keywords to search for
            context_length: Characters to include around keyword
            
        Returns:
            List of snippet strings
        """
        snippets = set()
        text_lower = text.lower()

        for keyword in keywords:
            keyword_lower = keyword.lower()
            start = 0

            while True:
                pos = text_lower.find(keyword_lower, start)
                if pos == -1:
                    break

                # Extract context
                snippet_start = max(0, pos - context_length)
                snippet_end = min(len(text), pos + len(keyword) + context_length)
                snippet = text[snippet_start:snippet_end].strip()

                # Add ellipsis if truncated
                if snippet_start > 0:
                    snippet = "..." + snippet
                if snippet_end < len(text):
                    snippet = snippet + "..."

                snippets.add(snippet)
                start = pos + 1

        return list(snippets)[:5]  # Return top 5 snippets

    def reset(self):
        """Reset the feature engineer state."""
        self.vectorizer = None
        self.job_description_vector = None
        self.resume_vectors = None
        self.feature_names = None
        self.processed_texts = {}
        logger.info("Feature engineer reset")
