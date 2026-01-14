"""
Citation and source tracking system
"""

from typing import List, Dict, Optional
from datetime import datetime


class CitationGenerator:
    """Generate citations and track sources"""
    
    def __init__(self):
        pass
    
    def generate_citation(self, metadata: Dict, chunk_index: Optional[int] = None) -> str:
        """
        Generate a citation string from metadata
        
        Args:
            metadata: Document metadata
            chunk_index: Optional chunk index within document
            
        Returns:
            Citation string
        """
        parts = []
        
        # File name
        file_name = metadata.get('file_name', 'Unknown')
        parts.append(file_name)
        
        # Page number (for PDFs)
        if 'page' in metadata:
            parts.append(f"p.{metadata['page']}")
        
        # Chunk index
        if chunk_index is not None:
            parts.append(f"chunk {chunk_index + 1}")
        
        # Author (if available)
        if 'author' in metadata and metadata['author']:
            parts.append(f"by {metadata['author']}")
        
        citation = ", ".join(parts)
        return f"[{citation}]"
    
    def format_sources(self, sources: List[Dict]) -> str:
        """
        Format sources as a readable string
        
        Args:
            sources: List of source dictionaries
            
        Returns:
            Formatted sources string
        """
        if not sources:
            return "No sources found."
        
        lines = ["Sources:"]
        for i, source in enumerate(sources, 1):
            metadata = source.get('metadata', {})
            citation = self.generate_citation(metadata)
            score = source.get('score', 0.0)
            
            lines.append(f"{i}. {citation} (relevance: {score:.2f})")
            # Add preview of document content
            doc_preview = source.get('document', '')[:100]
            if doc_preview:
                lines.append(f"   Preview: {doc_preview}...")
        
        return "\n".join(lines)
    
    def embed_citations_in_answer(self, answer: str, sources: List[Dict]) -> str:
        """
        Embed citation numbers in the answer text
        
        Args:
            answer: Generated answer text
            sources: List of source documents
            
        Returns:
            Answer with embedded citations
        """
        # Simple implementation: append citations at the end
        # More sophisticated implementations could detect references in the text
        citation_text = self.format_sources(sources)
        return f"{answer}\n\n{citation_text}"
