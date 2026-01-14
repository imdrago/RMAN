"""
LLM client factory for creating appropriate LLM client based on configuration
"""

from typing import Dict, Optional
import os

from .base_llm_client import BaseLLMClient
from .llamacpp_client import LlamaCppClient


class LLMClientFactory:
    """Factory for creating LLM clients"""
    
    @staticmethod
    def create_client_from_config(config: Dict) -> BaseLLMClient:
        """
        Create LLM client from configuration dictionary
        
        Args:
            config: Configuration dictionary
            
        Returns:
            BaseLLMClient instance
        """
        llm_config = config.get("llm", {})
        mode = llm_config.get("mode", "llamacpp")
        
        if mode == "llamacpp":
            llamacpp_config = llm_config.get("llamacpp", {})
            model_path = llamacpp_config.get("model_path")
            if model_path is None:
                raise ValueError("model_path is required for llama.cpp mode in config.llm.llamacpp.model_path")
            
            return LlamaCppClient(
                model_path=model_path,
                context_length=llamacpp_config.get("context_length", 4096),
                n_threads=llamacpp_config.get("n_threads"),
                n_gpu_layers=llamacpp_config.get("n_gpu_layers", -1),
                max_tokens=llamacpp_config.get("max_tokens", 512),
                kv_cache_minimized=llamacpp_config.get("kv_cache_minimized", False)
            )
        else:
            raise ValueError(f"Unknown LLM mode: {mode}. Only 'llamacpp' mode is supported.")
    
    @staticmethod
    def create_client(
        mode: Optional[str] = None,
        model_name: Optional[str] = None,
        model_path: Optional[str] = None,
        context_length: int = 2048,
        **kwargs
    ) -> BaseLLMClient:
        """
        Create LLM client directly
        
        Args:
            mode: "llamacpp" (None to check environment variable)
            model_path: GGUF model file path (required for llama.cpp mode)
            context_length: Context length
            **kwargs: Additional options
            
        Returns:
            BaseLLMClient instance
        """
        # Check environment variable if mode not specified
        if mode is None:
            mode = os.getenv("LLM_MODE", "llamacpp")
        
        if mode == "llamacpp":
            if model_path is None:
                raise ValueError("model_path is required for llama.cpp mode")
            return LlamaCppClient(
                model_path=model_path,
                context_length=context_length,
                **kwargs
            )
        else:
            raise ValueError(f"Unknown mode: {mode}. Only 'llamacpp' mode is supported.")
