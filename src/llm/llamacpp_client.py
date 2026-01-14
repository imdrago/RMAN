"""
llama.cpp client for LLM integration (deployment mode)
"""

from typing import List, Dict, Optional
import time

try:
    from llama_cpp import Llama
    LLAMACPP_AVAILABLE = True
except ImportError:
    LLAMACPP_AVAILABLE = False
    Llama = None

from .base_llm_client import BaseLLMClient


class LlamaCppClient(BaseLLMClient):
    """llama.cpp client for LLM (deployment environment)"""
    
    def __init__(
        self,
        model_path: str,
        context_length: int = 2048,
        n_threads: Optional[int] = None,
        n_gpu_layers: int = 0,
        max_tokens: int = 256
    ):
        """
        Initialize llama.cpp client
        
        Args:
            model_path: Path to GGUF model file
            context_length: Maximum context length in tokens
            n_threads: Number of CPU threads (None for auto)
            n_gpu_layers: Number of GPU layers (0 for CPU only)
            max_tokens: Maximum tokens to generate (default)
        """
        if not LLAMACPP_AVAILABLE:
            raise ImportError(
                "llama-cpp-python is not installed. "
                "Install it with: pip install llama-cpp-python"
            )
        
        self.model_path = model_path
        self.context_length = context_length
        self.max_tokens = max_tokens
        self.n_gpu_layers = n_gpu_layers
        self.n_threads = n_threads
        
        try:
            self.llm = Llama(
                model_path=model_path,
                n_ctx=context_length,
                n_threads=n_threads,
                n_gpu_layers=n_gpu_layers,
                verbose=False
            )
            self._model_loaded = True
        except Exception as e:
            raise Exception(f"Failed to load llama.cpp model: {str(e)}")
    
    def generate(
        self,
        prompt: str,
        context: Optional[List[str]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Generate text using llama.cpp"""
        full_prompt = self._build_prompt(prompt, context, system_prompt)
        
        try:
            response = self.llm(
                full_prompt,
                max_tokens=max_tokens or self.max_tokens,
                temperature=temperature,
                stop=["User:", "System:", "\n\nUser:", "\n\nSystem:"],
                echo=False
            )
            
            if 'choices' in response and len(response['choices']) > 0:
                return response['choices'][0]['text'].strip()
            else:
                return ""
        except Exception as e:
            raise Exception(f"Error generating text with llama.cpp: {str(e)}")
    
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
        """Generate text with timing information"""
        full_prompt = self._build_prompt(prompt, context, system_prompt)
        
        start_total = time.perf_counter()
        first_token_time = None
        last_token_time = None
        response_text = ""
        
        try:
            # Streaming generation
            stream = self.llm(
                full_prompt,
                max_tokens=max_tokens or self.max_tokens,
                temperature=temperature,
                stop=["User:", "System:", "\n\nUser:", "\n\nSystem:"],
                echo=False,
                stream=True
            )
            
            for chunk in stream:
                if first_token_time is None:
                    first_token_time = time.perf_counter()
                
                if 'choices' in chunk and len(chunk['choices']) > 0:
                    delta = chunk['choices'][0].get('delta', {})
                    if 'content' in delta:
                        response_text += delta['content']
                    elif 'text' in chunk['choices'][0]:
                        # Fallback for different response formats
                        response_text += chunk['choices'][0]['text']
                
                last_token_time = time.perf_counter()
            
            if first_token_time is None:
                first_token_time = start_total
                last_token_time = start_total
            
            ttft = first_token_time - start_total
            generation_time = last_token_time - first_token_time
            total_time = last_token_time - start_total
            
            return {
                'response': response_text.strip(),
                'ttft': round(ttft, 3),
                'generation_time': round(generation_time, 3),
                'total_time': round(total_time, 3)
            }
        except Exception as e:
            raise Exception(f"Error generating text with llama.cpp: {str(e)}")
    
    def preload_model(self, **kwargs) -> bool:
        """Preload model (already loaded in __init__)"""
        return self._model_loaded
    
    def unload_model(self) -> bool:
        """Unload model (llama.cpp manages memory automatically)"""
        # llama.cpp automatically manages memory
        # We can't explicitly unload, but we can mark as unloaded
        return True
