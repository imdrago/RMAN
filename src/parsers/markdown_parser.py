"""
Markdown document parser
"""

import markdown
from typing import Dict
from pathlib import Path


class MarkdownParser:
    """Parser for Markdown documents"""
    
    def __init__(self):
        self.supported_extensions = ['.md', '.markdown']
        self.md = markdown.Markdown()
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse a Markdown file and extract text with metadata
        
        Args:
            file_path: Path to the Markdown file
            
        Returns:
            Dictionary containing:
                - text: Extracted text (raw markdown)
                - html: HTML converted from markdown
                - metadata: Document metadata
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Convert markdown to HTML
            html = self.md.convert(content)
            
            metadata = {
                'file_path': str(file_path),
                'file_name': Path(file_path).name,
                'file_type': 'markdown',
            }
            
            return {
                'text': content,
                'html': html,
                'metadata': metadata
            }
        except Exception as e:
            raise Exception(f"Error parsing Markdown {file_path}: {str(e)}")
    
    def can_parse(self, file_path: str) -> bool:
        """Check if the file can be parsed by this parser"""
        return Path(file_path).suffix.lower() in self.supported_extensions
