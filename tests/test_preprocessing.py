"""
Unit Tests for Text Preprocessing Module.
"""

import pytest
from src.preprocessing import TextPreprocessor


class TestTextPreprocessor:
    """Test cases for TextPreprocessor class."""

    def test_remove_special_characters(self):
        """Test removal of special characters."""
        preprocessor = TextPreprocessor()
        text = "Hello!@#$%World123"
        result = preprocessor.remove_special_characters(text)
        assert result == "HelloWorld123"

    def test_lowercase(self):
        """Test text lowercasing."""
        preprocessor = TextPreprocessor()
        text = "HELLO WORLD"
        result = preprocessor.lowercase(text)
        assert result == "hello world"

    def test_remove_urls(self):
        """Test URL removal."""
        preprocessor = TextPreprocessor()
        text = "Visit https://example.com for more info"
        result = preprocessor.remove_urls(text)
        assert "https://" not in result

    def test_remove_stopwords(self):
        """Test stopword removal."""
        preprocessor = TextPreprocessor()
        text = "the quick brown fox jumps over the lazy dog"
        result = preprocessor.remove_stopwords(text)
        assert "the" not in result.lower()

    def test_preprocess(self):
        """Test complete preprocessing pipeline."""
        preprocessor = TextPreprocessor()
        text = "VISIT https://example.com EMAIL: test@test.com Skills: Python, SQL"
        result = preprocessor.preprocess(text)
        assert len(result) < len(text)
        assert result == result.lower()
