from abc import ABC, abstractmethod
import logging
from typing import Dict, Type

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
from PyPDF2 import PdfReader


class BaseParser(ABC):
    @abstractmethod
    def parse(self, filepath: str) -> str:
        pass


class TextParser(BaseParser):
    def parse(self, filepath: str) -> str:
        try:
            with open(filepath, "r") as f:
                return f.read()
        except FileNotFoundError:
            raise ValueError(f"File not found: {filepath}")
        except PermissionError:
            raise ValueError(f"Permission denied: {filepath}")
        except IsADirectoryError:
            raise ValueError(f"Expected a file, got a directory: {filepath}")
        except UnicodeDecodeError:
            raise ValueError(f"Unable to decode file as text: {filepath}")
        except OSError as e:
            raise ValueError(f"Error reading file {filepath}: {e}")


class PDFParser(BaseParser):
    """Parser for PDF files with OCR fallback for image-based PDFs."""

    def parse(self, filepath: str) -> str:
        # First, try extracting text with PyPDF2 (works for text-based PDFs)
        text = self._extract_with_pypdf2(filepath)
        if text.strip():
            return text

        # Fall back to OCR with pytesseract and fitz for image-based PDFs
        logging.info(
            f"PyPDF2 extraction failed or empty for {filepath}, falling back to OCR"
        )
        return self._extract_with_ocr(filepath)

    def _extract_with_pypdf2(self, filepath: str) -> str:
        """Extract text using PyPDF2."""
        try:
            reader = PdfReader(filepath)
            text_parts = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            return "\n".join(text_parts)
        except Exception as e:
            logging.warning(f"PyPDF2 extraction failed for {filepath}: {e}")
            return ""

    def _extract_with_ocr(self, filepath: str) -> str:
        """Extract text using OCR (pytesseract + PyMuPDF)."""
        try:
            doc = fitz.open(filepath)
            text_parts = []
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                # Render page to image
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                # Run OCR on the image
                page_text = pytesseract.image_to_string(img)
                if page_text:
                    text_parts.append(page_text)
            doc.close()
            return "\n".join(text_parts)
        except Exception as e:
            raise ValueError(f"OCR extraction failed for {filepath}: {e}")


class ParserFactory:
    """Factory to register and retrieve parsers based on file type."""

    _parsers: Dict[str, Type[BaseParser]] = {}

    @classmethod
    def register(cls, extension: str, parser_class: Type[BaseParser]) -> None:
        """Register a parser class for a file extension."""
        cls._parsers[extension.lower()] = parser_class

    @classmethod
    def get_parser(cls, extension: str) -> BaseParser:
        """Get a parser instance for the given file extension."""
        ext = extension.lower()
        if ext not in cls._parsers:
            raise ValueError(f"No parser registered for extension: {extension}")
        return cls._parsers[ext]()


# Register default parsers
ParserFactory.register(".txt", TextParser)
ParserFactory.register(".pdf", PDFParser)


class FileParser:
    """Single interface for parsing any supported file type."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self._parser = self._get_parser_for_file()

    def _get_parser_for_file(self) -> BaseParser:
        """Determine the appropriate parser based on file extension."""
        import os

        _, ext = os.path.splitext(self.filepath)
        if not ext:
            raise ValueError(f"Cannot determine file type for: {self.filepath}")
        return ParserFactory.get_parser(ext)

    def parse(self) -> str:
        """Parse the file and return its text content."""
        return self._parser.parse(self.filepath)
