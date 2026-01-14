"""
PDF document parser using PyMuPDF
"""

import fitz  # PyMuPDF
from typing import List, Dict, Optional
from pathlib import Path


class PDFParser:
    """Parser for PDF documents"""
    
    def __init__(self):
        self.supported_extensions = ['.pdf']
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse a PDF file and extract text with metadata
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dictionary containing:
                - text: Extracted text
                - metadata: Document metadata
                - pages: List of page texts with page numbers
        """
        try:
            doc = fitz.open(file_path)
            text_parts = []
            pages = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                page_text = page.get_text()
                text_parts.append(page_text)
                pages.append({
                    'page': page_num + 1,
                    'text': page_text
                })
            
            full_text = '\n\n'.join(text_parts)
            
            metadata = {
                'file_path': str(file_path),
                'file_name': Path(file_path).name,
                'file_type': 'pdf',
                'page_count': len(doc),
                'title': doc.metadata.get('title', ''),
                'author': doc.metadata.get('author', ''),
                'subject': doc.metadata.get('subject', ''),
                'creator': doc.metadata.get('creator', ''),
            }
            
            doc.close()
            
            return {
                'text': full_text,
                'metadata': metadata,
                'pages': pages
            }
        except Exception as e:
            raise Exception(f"Error parsing PDF {file_path}: {str(e)}")
    
    def can_parse(self, file_path: str) -> bool:
        """Check if the file can be parsed by this parser"""
        return Path(file_path).suffix.lower() in self.supported_extensions
