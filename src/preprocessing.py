"""
Text Preprocessing Module.

Handles text cleaning, normalization, and preparation for feature engineering.
"""

import re
import logging
from typing import List, Set, Optional
import nltk

from .config import STOPWORDS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')


class TextPreprocessor:
    """
    Text preprocessing pipeline for resume and job description texts.
    
    Includes: lowercasing, removing special characters, tokenization,
    stopword removal, and text normalization.
    """

    @staticmethod
    def remove_special_characters(text: str) -> str:
        """
        Remove special characters and keep only alphanumeric and spaces.
        
        Args:
            text: Input text
            
        Returns:
            Text with special characters removed
        """
        # Keep alphanumeric, spaces, and hyphens
        text = re.sub(r"[^a-zA-Z0-9\s\-]", " ", text)
        # Remove multiple spaces
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    @staticmethod
    def remove_urls(text: str) -> str:
        """
        Remove URLs from text.
        
        Args:
            text: Input text
            
        Returns:
            Text without URLs
        """
        url_pattern = r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+"
        return re.sub(url_pattern, "", text)

    @staticmethod
    def remove_emails(text: str) -> str:
        """
        Remove email addresses from text.
        
        Args:
            text: Input text
            
        Returns:
            Text without email addresses
        """
        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        return re.sub(email_pattern, "", text)

    @staticmethod
    def remove_phone_numbers(text: str) -> str:
        """
        Remove phone numbers from text.
        
        Args:
            text: Input text
            
        Returns:
            Text without phone numbers
        """
        # Pattern for common phone formats
        phone_pattern = r"\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b"
        return re.sub(phone_pattern, "", text)

    @staticmethod
    def lowercase(text: str) -> str:
        """
        Convert text to lowercase.
        
        Args:
            text: Input text
            
        Returns:
            Lowercase text
        """
        return text.lower()

    @staticmethod
    def remove_extra_whitespace(text: str) -> str:
        """
        Remove extra whitespace and normalize line breaks.
        
        Args:
            text: Input text
            
        Returns:
            Text with normalized whitespace
        """
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    @staticmethod
    def remove_stopwords(text: str, stopwords: Optional[Set[str]] = None) -> str:
        """
        Remove stopwords from text.
        
        Args:
            text: Input text
            stopwords: Set of stopwords to remove (uses default if None)
            
        Returns:
            Text without stopwords
        """
        if stopwords is None:
            stopwords = STOPWORDS

        tokens = text.split()
        filtered_tokens = [
            token for token in tokens
            if token.lower() not in stopwords and len(token) > 2
        ]
        return " ".join(filtered_tokens)

    @staticmethod
    def tokenize(text: str) -> List[str]:
        """
        Tokenize text into words.
        
        Args:
            text: Input text
            
        Returns:
            List of tokens
        """
        return text.split()

    @classmethod
    def preprocess(
        cls,
        text: str,
        remove_stopwords_flag: bool = True,
        remove_urls_flag: bool = True,
        remove_emails_flag: bool = True,
        remove_phone_flag: bool = True,
    ) -> str:
        """
        Complete preprocessing pipeline.
        
        Args:
            text: Input text to preprocess
            remove_stopwords_flag: Whether to remove stopwords
            remove_urls_flag: Whether to remove URLs
            remove_emails_flag: Whether to remove emails
            remove_phone_flag: Whether to remove phone numbers
            
        Returns:
            Preprocessed text
        """
        if not text or not isinstance(text, str):
            return ""

        # Remove URLs
        if remove_urls_flag:
            text = cls.remove_urls(text)

        # Remove emails
        if remove_emails_flag:
            text = cls.remove_emails(text)

        # Remove phone numbers
        if remove_phone_flag:
            text = cls.remove_phone_numbers(text)

        # Lowercase
        text = cls.lowercase(text)

        # Remove special characters
        text = cls.remove_special_characters(text)

        # Remove extra whitespace
        text = cls.remove_extra_whitespace(text)

        # Remove stopwords
        if remove_stopwords_flag:
            text = cls.remove_stopwords(text)

        logger.debug(f"Preprocessing complete. Original length: {len(text)}")

        return text

    @classmethod
    def preprocess_batch(
        cls,
        texts: dict,
        remove_stopwords_flag: bool = True,
    ) -> dict:
        """
        Preprocess multiple texts at once.
        
        Args:
            texts: Dictionary with filename as key and text as value
            remove_stopwords_flag: Whether to remove stopwords
            
        Returns:
            Dictionary with preprocessed texts
        """
        preprocessed = {}
        for name, text in texts.items():
            try:
                preprocessed[name] = cls.preprocess(
                    text,
                    remove_stopwords_flag=remove_stopwords_flag
                )
            except Exception as e:
                logger.error(f"Error preprocessing {name}: {str(e)}")
                continue

        logger.info(f"Preprocessed {len(preprocessed)} texts")
        return preprocessed
