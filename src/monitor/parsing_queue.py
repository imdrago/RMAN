"""
Queue management for documents pending parsing
"""

import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class ParsingQueue:
    """Manage queue of documents pending user approval for parsing"""
    
    def __init__(self, queue_file: str = "data/parsing_queue.json"):
        """
        Initialize parsing queue
        
        Args:
            queue_file: Path to JSON file storing the queue
        """
        self.queue_file = Path(queue_file)
        self.queue_file.parent.mkdir(parents=True, exist_ok=True)
        self.queue: List[Dict] = []
        self._load_queue()
    
    def _load_queue(self):
        """Load queue from file"""
        if self.queue_file.exists():
            try:
                with open(self.queue_file, 'r', encoding='utf-8') as f:
                    self.queue = json.load(f)
            except Exception as e:
                print(f"Error loading queue: {e}")
                self.queue = []
        else:
            self.queue = []
    
    def _save_queue(self):
        """Save queue to file"""
        try:
            with open(self.queue_file, 'w', encoding='utf-8') as f:
                json.dump(self.queue, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving queue: {e}")
    
    def add(self, file_path: str, metadata: Optional[Dict] = None):
        """
        Add a document to the queue
        
        Args:
            file_path: Path to the document
            metadata: Optional metadata about the document
        """
        # Check if already in queue
        if any(item['file_path'] == file_path for item in self.queue):
            return
        
        queue_item = {
            'file_path': file_path,
            'added_at': datetime.now().isoformat(),
            'metadata': metadata or {},
            'status': 'pending'
        }
        
        self.queue.append(queue_item)
        self._save_queue()
    
    def remove(self, file_path: str):
        """Remove a document from the queue"""
        self.queue = [item for item in self.queue if item['file_path'] != file_path]
        self._save_queue()
    
    def get_pending(self, max_age_hours: int = 24) -> List[Dict]:
        """
        Get pending documents that need user approval
        
        Args:
            max_age_hours: Maximum age in hours for pending items
            
        Returns:
            List of pending queue items
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        pending = []
        
        for item in self.queue:
            if item['status'] == 'pending':
                added_at = datetime.fromisoformat(item['added_at'])
                if added_at >= cutoff_time:
                    pending.append(item)
        
        return pending
    
    def approve(self, file_path: str) -> bool:
        """
        Approve a document for parsing (remove from queue)
        
        Args:
            file_path: Path to the document
            
        Returns:
            True if document was in queue and removed, False otherwise
        """
        if any(item['file_path'] == file_path for item in self.queue):
            self.remove(file_path)
            return True
        return False
    
    def reject(self, file_path: str):
        """
        Reject a document (mark as rejected but keep in queue for later)
        
        Args:
            file_path: Path to the document
        """
        for item in self.queue:
            if item['file_path'] == file_path:
                item['status'] = 'rejected'
                item['rejected_at'] = datetime.now().isoformat()
                self._save_queue()
                break
    
    def clear(self):
        """Clear all items from the queue"""
        self.queue = []
        self._save_queue()
    
    def size(self) -> int:
        """Get the size of the queue"""
        return len(self.queue)
