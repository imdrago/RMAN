"""
Text chunking strategies for different document types
"""

from typing import List, Dict
import re


class TextChunker:
    """Chunk text into smaller pieces for embedding"""
    
    def __init__(self, chunk_size: int = 512, overlap: int = 50):
        """
        Initialize text chunker
        
        Args:
            chunk_size: Target chunk size in tokens (approximate)
            overlap: Overlap size between chunks in tokens
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Chunk text into smaller pieces
        
        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to each chunk
            
        Returns:
            List of chunk dictionaries, each containing:
                - text: Chunk text
                - chunk_index: Index of chunk
                - metadata: Chunk metadata
        """
        if not text.strip():
            return []
        
        # Simple token estimation (1 token ≈ 4 characters for English)
        char_per_token = 4
        chunk_char_size = self.chunk_size * char_per_token
        overlap_char_size = self.overlap * char_per_token
        
        chunks = []
        sentences = self._split_sentences(text)
        
        current_chunk = []
        current_length = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # If adding this sentence would exceed chunk size, finalize current chunk
            if current_length + sentence_length > chunk_char_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    'text': chunk_text,
                    'chunk_index': chunk_index,
                    'metadata': metadata or {}
                })
                chunk_index += 1
                
                # Start new chunk with overlap
                if overlap_char_size > 0:
                    overlap_text = chunk_text[-overlap_char_size:]
                    current_chunk = [overlap_text] if overlap_text.strip() else []
                    current_length = len(overlap_text)
                else:
                    current_chunk = []
                    current_length = 0
            
            current_chunk.append(sentence)
            current_length += sentence_length + 1  # +1 for space
        
        # Add final chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append({
                'text': chunk_text,
                'chunk_index': chunk_index,
                'metadata': metadata or {}
            })
        
        return chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting (can be improved with NLTK or spaCy)
        # Split on sentence endings
        sentences = re.split(r'([.!?]\s+)', text)
        
        # Recombine sentences with their punctuation
        result = []
        for i in range(0, len(sentences) - 1, 2):
            if i + 1 < len(sentences):
                result.append(sentences[i] + sentences[i + 1])
            else:
                result.append(sentences[i])
        
        # Filter out empty sentences
        return [s.strip() for s in result if s.strip()]


class DocumentTypeChunker:
    """Chunker with document-type-specific strategies"""
    
    def __init__(self):
        self.chunkers = {
            'pdf': TextChunker(chunk_size=512, overlap=50),
            'markdown': TextChunker(chunk_size=256, overlap=25),
            'txt': TextChunker(chunk_size=512, overlap=50),
        }
    
    def chunk(self, text: str, doc_type: str, metadata: Dict = None) -> List[Dict]:
        """
        Chunk text based on document type
        
        Args:
            text: Text to chunk
            doc_type: Document type ('pdf', 'markdown', 'txt')
            metadata: Optional metadata
            
        Returns:
            List of chunks
        """
        chunker = self.chunkers.get(doc_type, self.chunkers['txt'])
        return chunker.chunk_text(text, metadata)
