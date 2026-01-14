"""
Base LLM client interface
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class BaseLLMClient(ABC):
    """Base interface for LLM clients"""
    
    def _build_prompt(
        self,
        prompt: str,
        context: Optional[List[str]] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Build full prompt with context and system prompt (common implementation)
        
        Args:
            prompt: User prompt
            context: Optional list of context documents
            system_prompt: Optional system prompt
            
        Returns:
            Full prompt string
        """
        parts = []
        
        if system_prompt:
            parts.append(f"System: {system_prompt}\n\n")
        
        if context:
            parts.append("Context:\n")
            for i, ctx in enumerate(context, 1):
                parts.append(f"[{i}] {ctx}\n")
            parts.append("\n")
        
        parts.append(f"User: {prompt}\n\nAssistant:")
        
        return "".join(parts)
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        context: Optional[List[str]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate text using LLM
        
        Args:
            prompt: User prompt
            context: Optional list of context documents
            system_prompt: Optional system prompt
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters
            
        Returns:
            Generated text
        """
        pass
    
    @abstractmethod
    def generate_with_timing(
        self,
        prompt: str,
        context: Optional[List[str]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        timeout: float = 600.0,
        **kwargs
    ) -> Dict:
        """
        Generate text with timing information (TTFT and total generation time)
        
        Args:
            prompt: User prompt
            context: Optional list of context documents
            system_prompt: Optional system prompt
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            timeout: Timeout in seconds
            
        Returns:
            Dictionary containing:
                - response: Generated text
                - ttft: Time to first token (seconds)
                - generation_time: Total generation time (seconds)
                - total_time: Total time including prompt processing
        """
        pass
    
    @abstractmethod
    def preload_model(self, **kwargs) -> bool:
        """
        Preload model into memory
        
        Args:
            **kwargs: Additional parameters
            
        Returns:
            True if successful
        """
        pass
    
    @abstractmethod
    def unload_model(self) -> bool:
        """
        Unload model from memory
        
        Returns:
            True if successful
        """
        pass
