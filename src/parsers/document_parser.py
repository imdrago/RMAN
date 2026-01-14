"""
Unified document parser that routes to appropriate parser
"""

from typing import Dict, Optional
from pathlib import Path

from .pdf_parser import PDFParser
from .markdown_parser import MarkdownParser
from .txt_parser import TXTParser


class DocumentParser:
    """Unified parser that routes to appropriate parser based on file type"""
    
    def __init__(self):
        self.parsers = [
            PDFParser(),
            MarkdownParser(),
            TXTParser(),
        ]
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse a document using the appropriate parser
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dictionary containing parsed content and metadata
        """
        file_path = str(file_path)
        
        if not Path(file_path).exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Find appropriate parser
        parser = self._get_parser(file_path)
        if parser is None:
            raise ValueError(f"No parser available for file: {file_path}")
        
        return parser.parse(file_path)
    
    def _get_parser(self, file_path: str):
        """Get the appropriate parser for the file"""
        for parser in self.parsers:
            if parser.can_parse(file_path):
                return parser
        return None
    
    def can_parse(self, file_path: str) -> bool:
        """Check if the file can be parsed"""
        return self._get_parser(file_path) is not None
