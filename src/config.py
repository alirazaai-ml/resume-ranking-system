"""
Configuration Settings for Resume Screening System.

This module contains all configuration constants and settings
for the resume screening application.
"""

import os
from pathlib import Path

# ============================================================================
# PATH CONFIGURATION
# ============================================================================
PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_RESUME_FOLDER = PROJECT_ROOT / "resumes"
DEFAULT_JOB_DESCRIPTION_FOLDER = PROJECT_ROOT / "job_descriptions"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

# Ensure directories exist
DEFAULT_RESUME_FOLDER.mkdir(exist_ok=True)
DEFAULT_JOB_DESCRIPTION_FOLDER.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ============================================================================
# FILE PROCESSING CONFIGURATION
# ============================================================================
SUPPORTED_RESUME_FORMATS = [".pdf", ".docx", ".doc", ".txt"]
SUPPORTED_JOB_FORMATS = [".pdf", ".docx", ".doc", ".txt"]
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# ============================================================================
# TEXT PROCESSING CONFIGURATION
# ============================================================================
STOPWORDS = {
    # Common English stopwords
    "a", "about", "above", "after", "again", "against", "all", "am", "an",
    "and", "any", "are", "aren't", "as", "at", "be", "because", "been",
    "before", "being", "below", "between", "both", "but", "by", "can't",
    "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't",
    "doing", "don't", "down", "during", "each", "few", "for", "from",
    "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having",
    "he", "he'd", "he'll", "he's", "her", "here", "here's", "hers", "herself",
    "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm", "i've",
    "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's",
    "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not", "of",
    "off", "on", "once", "only", "or", "other", "ought", "our", "ours",
    "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd",
    "she'll", "she's", "should", "shouldn't", "so", "some", "such", "than",
    "that", "that's", "the", "their", "theirs", "them", "themselves", "then",
    "there", "there's", "these", "they", "they'd", "they'll", "they're",
    "they've", "this", "those", "through", "to", "too", "under", "until",
    "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've",
    "were", "weren't", "what", "what's", "when", "when's", "where", "where's",
    "which", "while", "who", "who's", "whom", "why", "why's", "with",
    "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've",
    "your", "yours", "yourself", "yourselves",
    # Common pronouns and articles
    "also", "been", "being", "have", "has", "had", "having",
    # Common filler words
    "etc", "ie", "e.g", "i.e", "etc.",
}

MIN_TEXT_LENGTH = 50  # Minimum characters in a document for processing
TEXT_ENCODING = "utf-8"

# ============================================================================
# TF-IDF AND VECTORIZATION CONFIGURATION
# ============================================================================
TFIDF_MAX_FEATURES = 5000
TFIDF_NGRAM_RANGE = (1, 2)  # Unigrams and bigrams
TFIDF_MIN_DF = 1  # Minimum document frequency
TFIDF_MAX_DF = 0.95  # Maximum document frequency (as proportion)
TFIDF_LOWERCASE = True
TFIDF_STOP_WORDS = "english"

# ============================================================================
# RANKING CONFIGURATION
# ============================================================================
DEFAULT_TOP_K = 10
MAX_TOP_K = 50
MIN_SCORE_THRESHOLD = 0.0  # Minimum similarity score to display

# ============================================================================
# UI CONFIGURATION
# ============================================================================
STREAMLIT_THEME = "light"
PAGE_TITLE = "Resume Screening System"
PAGE_ICON = "📄"
LAYOUT = "wide"

# Color Scheme (Professional Blue Theme)
PRIMARY_COLOR = "#1d5fa8"
SECONDARY_COLOR = "#0f2d5c"
ACCENT_COLOR = "#2c7be5"
SUCCESS_COLOR = "#10b981"
WARNING_COLOR = "#f59e0b"
ERROR_COLOR = "#ef4444"
BACKGROUND_COLOR = "#f8fafc"
CARD_BACKGROUND = "#ffffff"

# UI Elements
SIDEBAR_WIDTH = 300
MAX_RESULTS_PER_TABLE = 50

# ============================================================================
# EXPORT CONFIGURATION
# ============================================================================
EXPORT_FORMAT = "csv"
EXPORT_INCLUDE_COLUMNS = [
    "Rank",
    "Resume Name",
    "Score (%)",
    "Matched Keywords",
    "Keyword Count",
    "Match Frequency",
]

# ============================================================================
# VISUALIZATION CONFIGURATION
# ============================================================================
CHART_HEIGHT = 400
CHART_WIDTH = 600
CHART_THEME = "plotly_white"
DEFAULT_BINS = 10  # For histogram

# ============================================================================
# PROCESSING CONFIGURATION
# ============================================================================
BATCH_SIZE = 10
USE_CACHING = True
CACHE_TIMEOUT = 3600  # 1 hour in seconds

# ============================================================================
# DEBUG CONFIGURATION
# ============================================================================
DEBUG_MODE = False
VERBOSE_LOGGING = True

# ============================================================================
# SAMPLE DATA CONFIGURATION
# ============================================================================
SAMPLE_JOB_DESCRIPTION_NAME = "Data Scientist Job Description"
SAMPLE_RESUMES = [
    "Data_Scientist_Resume.txt",
    "Software_Engineer_Resume.txt",
    "Data_Analyst_Resume.txt",
    "Project_Manager_Resume.txt",
]

# ============================================================================
# EXPORT CONFIGURATION
# ============================================================================
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
CSV_DELIMITER = ","

# ============================================================================
# ERROR MESSAGES
# ============================================================================
ERROR_MESSAGES = {
    "no_resumes": "❌ No resume files found. Please upload resumes or check the resumes folder.",
    "no_job_desc": "❌ No job description provided. Please upload or select a job description.",
    "invalid_file": "❌ Invalid file format. Supported formats: PDF, DOCX, DOC, TXT",
    "file_too_large": f"❌ File size exceeds {MAX_FILE_SIZE_MB}MB limit.",
    "extraction_failed": "❌ Failed to extract text from file. Please check the file format.",
    "processing_error": "❌ An error occurred during processing. Please try again.",
}

# ============================================================================
# SUCCESS MESSAGES
# ============================================================================
SUCCESS_MESSAGES = {
    "screening_complete": "✅ Screening completed successfully!",
    "export_successful": "✅ Results exported successfully!",
    "file_uploaded": "✅ File uploaded successfully!",
}

# ============================================================================
# INFO MESSAGES
# ============================================================================
INFO_MESSAGES = {
    "processing": "⏳ Processing resumes...",
    "calculating_scores": "📊 Calculating similarity scores...",
    "generating_report": "📋 Generating report...",
}
