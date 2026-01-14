"""
Configuration manager for benchmark tests
"""

import json
from pathlib import Path
from typing import Dict, Optional


class ConfigManager:
    """Manage benchmark configuration files"""
    
    def __init__(self, config_path: str = "config/benchmark_config.json"):
        """
        Initialize config manager
        
        Args:
            config_path: Path to benchmark config file
        """
        self.config_path = Path(config_path)
        self.config: Dict = {}
    
    def load_config(self) -> Dict:
        """
        Load configuration from file
        
        Returns:
            Configuration dictionary
        """
        if not self.config_path.exists():
            # Create default config if not exists
            self._create_default_config()
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Remove BOM if present
            if content.startswith('\ufeff'):
                content = content[1:]
            
            # Normalize line endings (remove \r for Windows compatibility)
            content = content.replace('\r\n', '\n').replace('\r', '\n')
            
            # First, try to parse as-is (if no comments)
            try:
                self.config = json.loads(content)
            except json.JSONDecodeError:
                # If parsing fails, try removing comments
                # Remove comments (lines starting with // or #)
                lines = []
                for line in content.split('\n'):
                    # Remove inline // comments
                    if '//' in line:
                        # Check if // is inside a string
                        quote_count = line[:line.find('//')].count('"')
                        if quote_count % 2 == 0:  # Even number means not in string
                            line = line[:line.find('//')]
                    
                    # Remove # comments but preserve strings
                    if '#' in line:
                        hash_pos = line.find('#')
                        before_hash = line[:hash_pos]
                        # Check if we're inside a string (odd number of quotes)
                        if before_hash.count('"') % 2 == 0:
                            # Not in a string, remove comment
                            line = line[:hash_pos]
                    
                    lines.append(line.rstrip())
                
                content_cleaned = '\n'.join(lines)
                self.config = json.loads(content_cleaned)
        except json.JSONDecodeError as e:
            # Provide more helpful error message
            error_msg = (
                f"Error loading benchmark config: Invalid JSON\n"
                f"File: {self.config_path}\n"
                f"Line: {e.lineno}, Column: {e.colno}\n"
                f"Error: {str(e)}\n"
            )
            if e.lineno and 'content' in locals():
                lines_list = content.split('\n')
                start_line = max(0, e.lineno - 2)
                end_line = min(len(lines_list), e.lineno + 1)
                error_msg += f"Problematic content around error:\n"
                for i in range(start_line, end_line):
                    marker = ">>> " if i == e.lineno - 1 else "    "
                    error_msg += f"{marker}{i+1}: {lines_list[i]}\n"
            raise Exception(error_msg)
        except Exception as e:
            raise Exception(f"Error loading benchmark config: {str(e)}")
        
        # Validate config
        self._validate_config()
        
        return self.config
    
    def _create_default_config(self):
        """Create default benchmark config file"""
        default_config = {
            "max_search_results": 1,
            "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
            "chunk_size": 256,
            "chunk_overlap": 25,
            "vector_search_weight": 0.7,
            "bm25_weight": 0.3,
            "llm": {
                "mode": "llamacpp",
                "llamacpp": {
                    "model_path": "./models/kanana-nano-2.1b-instruct.Q4_K_M.gguf",
                    "context_length": 4096,
                    "max_tokens": 512,
                    "n_gpu_layers": -1,
                    "n_threads": None,
                    "kv_cache_minimized": False
                }
            }
        }
        
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        self.config = default_config
    
    def _validate_config(self):
        """Validate configuration values"""
        # Check weight sum
        vector_weight = self.config.get("vector_search_weight", 0.7)
        bm25_weight = self.config.get("bm25_weight", 0.3)
        
        if abs(vector_weight + bm25_weight - 1.0) > 0.01:
            raise ValueError(
                f"vector_search_weight ({vector_weight}) + bm25_weight ({bm25_weight}) "
                f"must sum to 1.0, got {vector_weight + bm25_weight}"
            )
        
        # Check positive values
        llm_config = self.config.get("llm", {})
        llamacpp_config = llm_config.get("llamacpp", {}) if llm_config else {}
        max_tokens = llamacpp_config.get("max_tokens", 512)
        if max_tokens <= 0:
            raise ValueError("llm.llamacpp.max_tokens must be positive")
        
        if self.config.get("max_search_results", 1) <= 0:
            raise ValueError("max_search_results must be positive")
    
    def get(self, key: str, default=None):
        """Get config value"""
        return self.config.get(key, default)
    
    def update_config(self, updates: Dict):
        """
        Update configuration values
        
        Args:
            updates: Dictionary of config values to update
        """
        self.config.update(updates)
        self._validate_config()
        
        # Save to file
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
