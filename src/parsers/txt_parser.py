"""
Plain text document parser
"""

from typing import Dict
from pathlib import Path


class TXTParser:
    """Parser for plain text documents"""
    
    def __init__(self):
        self.supported_extensions = ['.txt', '.text']
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse a text file and extract content with metadata
        
        Args:
            file_path: Path to the text file
            
        Returns:
            Dictionary containing:
                - text: Extracted text
                - metadata: Document metadata
        """
        try:
            # Try UTF-8 first, fallback to other encodings
            encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']
            content = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if content is None:
                raise Exception(f"Could not decode file {file_path} with any encoding")
            
            metadata = {
                'file_path': str(file_path),
                'file_name': Path(file_path).name,
                'file_type': 'txt',
            }
            
            return {
                'text': content,
                'metadata': metadata
            }
        except Exception as e:
            raise Exception(f"Error parsing text file {file_path}: {str(e)}")
    
    def can_parse(self, file_path: str) -> bool:
        """Check if the file can be parsed by this parser"""
        return Path(file_path).suffix.lower() in self.supported_extensions
