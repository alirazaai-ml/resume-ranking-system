"""
Resume Parser Module.

Handles extraction of text from various resume formats (PDF, DOCX, TXT).
"""

from io import BytesIO
import logging
from pathlib import Path
from typing import Optional, Dict, List
import re

try:
    from PyPDF2 import PdfReader
except ImportError:  # pragma: no cover - handled at runtime with a clear error message
    PdfReader = None
from docx import Document

from .config import (
    SUPPORTED_RESUME_FORMATS,
    MAX_FILE_SIZE_BYTES,
    TEXT_ENCODING,
    MIN_TEXT_LENGTH,
    ERROR_MESSAGES,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResumeParser:
    """
    Parser for extracting text from resume files in multiple formats.
    
    Supports: PDF, DOCX, DOC, TXT formats
    """

    @staticmethod
    def validate_file(file_path: Path) -> bool:
        """
        Validate if file exists and is in supported format.
        
        Args:
            file_path: Path to the resume file
            
        Returns:
            bool: True if file is valid, False otherwise
        """
        if not file_path.exists():
            logger.warning(f"File not found: {file_path}")
            return False

        if file_path.suffix.lower() not in SUPPORTED_RESUME_FORMATS:
            logger.warning(f"Unsupported format: {file_path.suffix}")
            return False

        if file_path.stat().st_size > MAX_FILE_SIZE_BYTES:
            logger.warning(f"File too large: {file_path}")
            return False

        return True

    @staticmethod
    def extract_from_pdf(file_path: Path) -> Optional[str]:
        """
        Extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            if PdfReader is None:
                logger.error("PyPDF2 is not installed in the active environment")
                return None

            text = []
            with open(file_path, "rb") as pdf_file:
                pdf_reader = PdfReader(pdf_file)
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text.append(page_text)
                    except Exception as e:
                        logger.warning(f"Error extracting page {page_num}: {str(e)}")
                        continue
            
            extracted_text = "\n".join(text)
            logger.info(f"Successfully extracted {len(text)} pages from {file_path.name}")
            return extracted_text if extracted_text.strip() else None

        except Exception as e:
            logger.error(f"Error reading PDF file {file_path}: {str(e)}")
            return None

    @staticmethod
    def extract_from_pdf_bytes(file_bytes: bytes, file_name: str = "uploaded.pdf") -> Optional[str]:
        """
        Extract text from PDF bytes.

        Args:
            file_bytes: Raw PDF file content.
            file_name: Friendly name used in logs.

        Returns:
            Extracted text or None if extraction fails.
        """
        try:
            if PdfReader is None:
                logger.error("PyPDF2 is not installed in the active environment")
                return None

            text = []
            pdf_reader = PdfReader(BytesIO(file_bytes))
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
                except Exception as page_error:
                    logger.warning(f"Error extracting page {page_num} from {file_name}: {str(page_error)}")
                    continue

            extracted_text = "\n".join(text)
            logger.info(f"Successfully extracted {len(text)} pages from {file_name}")
            return extracted_text if extracted_text.strip() else None

        except Exception as e:
            logger.error(f"Error reading PDF bytes for {file_name}: {str(e)}")
            return None

    @staticmethod
    def extract_from_docx(file_path: Path) -> Optional[str]:
        """
        Extract text from DOCX file.
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            doc = Document(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            
            # Extract text from tables if any
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text)
            
            text = "\n".join(paragraphs)
            logger.info(f"Successfully extracted from {file_path.name}")
            return text if text.strip() else None

        except Exception as e:
            logger.error(f"Error reading DOCX file {file_path}: {str(e)}")
            return None

    @staticmethod
    def extract_from_docx_bytes(file_bytes: bytes, file_name: str = "uploaded.docx") -> Optional[str]:
        """
        Extract text from DOCX bytes.

        Args:
            file_bytes: Raw DOCX file content.
            file_name: Friendly name used in logs.

        Returns:
            Extracted text or None if extraction fails.
        """
        try:
            doc = Document(BytesIO(file_bytes))
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text)

            text = "\n".join(paragraphs)
            logger.info(f"Successfully extracted from {file_name}")
            return text if text.strip() else None

        except Exception as e:
            logger.error(f"Error reading DOCX bytes for {file_name}: {str(e)}")
            return None

    @staticmethod
    def extract_from_txt(file_path: Path) -> Optional[str]:
        """
        Extract text from TXT file.
        
        Args:
            file_path: Path to TXT file
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            with open(file_path, "r", encoding=TEXT_ENCODING, errors="ignore") as txt_file:
                text = txt_file.read()
            
            logger.info(f"Successfully extracted from {file_path.name}")
            return text if text.strip() else None

        except Exception as e:
            logger.error(f"Error reading TXT file {file_path}: {str(e)}")
            return None

    @classmethod
    def extract_text(cls, file_path: Path) -> Optional[str]:
        """
        Extract text from resume file based on format.
        
        Args:
            file_path: Path to resume file
            
        Returns:
            Extracted text or None if extraction fails
        """
        if not cls.validate_file(file_path):
            return None

        file_suffix = file_path.suffix.lower()

        if file_suffix == ".pdf":
            return cls.extract_from_pdf(file_path)
        elif file_suffix in [".docx", ".doc"]:
            return cls.extract_from_docx(file_path)
        elif file_suffix == ".txt":
            return cls.extract_from_txt(file_path)
        else:
            logger.error(f"Unsupported file format: {file_suffix}")
            return None

    @classmethod
    def extract_text_from_bytes(cls, file_bytes: bytes, file_name: str) -> Optional[str]:
        """
        Extract text from uploaded file bytes.

        Args:
            file_bytes: Raw file content.
            file_name: Original file name including extension.

        Returns:
            Extracted text or None if extraction fails.
        """
        file_suffix = Path(file_name).suffix.lower()

        if file_suffix == ".pdf":
            return cls.extract_from_pdf_bytes(file_bytes, file_name=file_name)
        if file_suffix in [".docx", ".doc"]:
            return cls.extract_from_docx_bytes(file_bytes, file_name=file_name)
        if file_suffix == ".txt":
            try:
                text = file_bytes.decode(TEXT_ENCODING, errors="ignore")
                return text if text.strip() else None
            except Exception as e:
                logger.error(f"Error decoding TXT bytes for {file_name}: {str(e)}")
                return None

        logger.error(f"Unsupported file format for upload: {file_suffix}")
        return None

    @classmethod
    def parse_resumes_from_folder(cls, folder_path: Path) -> Dict[str, Optional[str]]:
        """
        Parse all resume files from a folder.
        
        Args:
            folder_path: Path to folder containing resume files
            
        Returns:
            Dictionary with filename as key and extracted text as value
        """
        resumes = {}

        if not folder_path.exists():
            logger.warning(f"Folder does not exist: {folder_path}")
            return resumes

        resume_files = [
            f for f in folder_path.iterdir()
            if f.suffix.lower() in SUPPORTED_RESUME_FORMATS
        ]

        logger.info(f"Found {len(resume_files)} resume files in {folder_path}")

        for resume_file in resume_files:
            try:
                text = cls.extract_text(resume_file)
                if text and len(text) >= MIN_TEXT_LENGTH:
                    resumes[resume_file.name] = text
                    logger.info(f"Parsed: {resume_file.name}")
                else:
                    logger.warning(f"Skipped {resume_file.name} - insufficient text content")
            except Exception as e:
                logger.error(f"Error parsing {resume_file.name}: {str(e)}")
                continue

        logger.info(f"Successfully parsed {len(resumes)} resumes")
        return resumes

    @classmethod
    def parse_job_description(cls, file_path: Path) -> Optional[str]:
        """
        Parse job description from file.
        
        Args:
            file_path: Path to job description file
            
        Returns:
            Extracted job description text or None
        """
        if not file_path.exists():
            logger.warning(f"Job description file not found: {file_path}")
            return None

        try:
            text = cls.extract_text(file_path)
            if text and len(text) >= MIN_TEXT_LENGTH:
                logger.info(f"Successfully parsed job description: {file_path.name}")
                return text
            else:
                logger.warning(f"Job description too short: {file_path.name}")
                return None

        except Exception as e:
            logger.error(f"Error parsing job description: {str(e)}")
            return None
