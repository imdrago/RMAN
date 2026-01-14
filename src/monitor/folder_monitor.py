"""
File system monitor for dedicated folder
Uses watchdog library for cross-platform file system monitoring
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Optional, Callable
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
import platform


class DocumentDetectedHandler(FileSystemEventHandler):
    """Handler for file system events"""
    
    def __init__(self, callback: Callable[[str], None], supported_extensions: List[str]):
        super().__init__()
        self.callback = callback
        self.supported_extensions = [ext.lower() for ext in supported_extensions]
        self.processed_files = set()  # Track processed files to avoid duplicates
    
    def on_created(self, event: FileSystemEvent):
        """Handle file creation event"""
        if event.is_directory:
            return
        
        file_path = event.src_path
        if self._is_supported_file(file_path) and file_path not in self.processed_files:
            self.processed_files.add(file_path)
            self.callback(file_path)
    
    def on_moved(self, event: FileSystemEvent):
        """Handle file move event (copy/paste)"""
        if event.is_directory:
            return
        
        # When a file is moved, dest_path contains the new location
        if hasattr(event, 'dest_path'):
            file_path = event.dest_path
        else:
            file_path = event.src_path
        
        if self._is_supported_file(file_path) and file_path not in self.processed_files:
            self.processed_files.add(file_path)
            self.callback(file_path)
    
    def _is_supported_file(self, file_path: str) -> bool:
        """Check if file has supported extension"""
        ext = Path(file_path).suffix.lower()
        return ext in self.supported_extensions


class FolderMonitor:
    """Monitor a dedicated folder for new documents"""
    
    def __init__(self, folder_path: str, supported_extensions: List[str] = None):
        """
        Initialize folder monitor
        
        Args:
            folder_path: Path to the dedicated folder to monitor
            supported_extensions: List of supported file extensions (e.g., ['.pdf', '.md', '.txt'])
        """
        self.folder_path = Path(folder_path)
        self.supported_extensions = supported_extensions or ['.pdf', '.md', '.markdown', '.txt', '.text']
        self.observer: Optional[Observer] = None
        self.callback: Optional[Callable[[str], None]] = None
        
        # Ensure folder exists
        if not self.folder_path.exists():
            self.folder_path.mkdir(parents=True, exist_ok=True)
    
    def start(self, callback: Callable[[str], None]):
        """
        Start monitoring the folder
        
        Args:
            callback: Function to call when a new document is detected
                     Callback receives the file path as argument
        """
        if self.observer is not None and self.observer.is_alive():
            raise RuntimeError("Monitor is already running")
        
        self.callback = callback
        event_handler = DocumentDetectedHandler(callback, self.supported_extensions)
        
        self.observer = Observer()
        self.observer.schedule(event_handler, str(self.folder_path), recursive=False)
        self.observer.start()
    
    def stop(self):
        """Stop monitoring the folder"""
        if self.observer is not None and self.observer.is_alive():
            self.observer.stop()
            self.observer.join()
            self.observer = None
    
    def is_running(self) -> bool:
        """Check if monitor is running"""
        return self.observer is not None and self.observer.is_alive()
    
    def get_existing_files(self) -> List[str]:
        """Get list of existing files in the folder"""
        files = []
        for file_path in self.folder_path.iterdir():
            if file_path.is_file():
                ext = file_path.suffix.lower()
                if ext in self.supported_extensions:
                    files.append(str(file_path))
        return files
