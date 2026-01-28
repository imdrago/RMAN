"""
SQLite database service for document metadata
"""
import sqlite3
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import json


class DocumentDB:
    """SQLite database manager for document metadata"""
    
    def __init__(self, db_path: str = "data/documents.db"):
        """
        Initialize database
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Folders table (max 3 levels deep)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS folders (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                parent_id TEXT,
                depth INTEGER DEFAULT 0,
                created_at TIMESTAMP NOT NULL,
                updated_at TIMESTAMP NOT NULL,
                FOREIGN KEY (parent_id) REFERENCES folders(id)
            )
        """)
        
        # Documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_size INTEGER,
                folder_id TEXT,
                status TEXT NOT NULL,
                progress INTEGER,
                added_at TIMESTAMP NOT NULL,
                completed_at TIMESTAMP,
                error_message TEXT,
                chunk_count INTEGER,
                embedding_model TEXT,
                is_link_broken INTEGER DEFAULT 0,
                last_checked_at TIMESTAMP,
                file_hash TEXT,
                file_modified_at TIMESTAMP,
                FOREIGN KEY (folder_id) REFERENCES folders(id)
            )
        """)
        
        # Training history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS training_history (
                id TEXT PRIMARY KEY,
                document_id TEXT NOT NULL,
                started_at TIMESTAMP NOT NULL,
                completed_at TIMESTAMP,
                status TEXT NOT NULL,
                log_message TEXT,
                FOREIGN KEY (document_id) REFERENCES documents(id)
            )
        """)
        
        # Search history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_history (
                id TEXT PRIMARY KEY,
                query TEXT NOT NULL,
                title TEXT,
                answer TEXT,
                sources TEXT,
                created_at TIMESTAMP NOT NULL
            )
        """)
        
        # Migrate existing tables (add new columns if they don't exist)
        self._migrate_schema(cursor)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_status ON documents(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_added_at ON documents(added_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_link_broken ON documents(is_link_broken)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_file_hash ON documents(file_hash)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_documents_folder_id ON documents(folder_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_folders_parent_id ON folders(parent_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_training_history_document_id ON training_history(document_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_search_history_created_at ON search_history(created_at)")
        
        conn.commit()
        conn.close()
    
    def _migrate_schema(self, cursor):
        """Migrate existing database schema to add new columns"""
        # Check if columns exist and add them if they don't
        cursor.execute("PRAGMA table_info(documents)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if "is_link_broken" not in columns:
            try:
                cursor.execute("ALTER TABLE documents ADD COLUMN is_link_broken INTEGER DEFAULT 0")
            except sqlite3.OperationalError:
                pass  # Column might already exist
        
        if "last_checked_at" not in columns:
            try:
                cursor.execute("ALTER TABLE documents ADD COLUMN last_checked_at TIMESTAMP")
            except sqlite3.OperationalError:
                pass
        
        if "file_hash" not in columns:
            try:
                cursor.execute("ALTER TABLE documents ADD COLUMN file_hash TEXT")
            except sqlite3.OperationalError:
                pass
        
        if "file_modified_at" not in columns:
            try:
                cursor.execute("ALTER TABLE documents ADD COLUMN file_modified_at TIMESTAMP")
            except sqlite3.OperationalError:
                pass
        
        if "folder_id" not in columns:
            try:
                cursor.execute("ALTER TABLE documents ADD COLUMN folder_id TEXT")
            except sqlite3.OperationalError:
                pass
        
        if "training_started_at" not in columns:
            try:
                cursor.execute("ALTER TABLE documents ADD COLUMN training_started_at TIMESTAMP")
            except sqlite3.OperationalError:
                pass
        
        if "training_duration" not in columns:
            try:
                cursor.execute("ALTER TABLE documents ADD COLUMN training_duration INTEGER")
            except sqlite3.OperationalError:
                pass
        
        # Check search_history table columns
        cursor.execute("PRAGMA table_info(search_history)")
        history_columns = [row[1] for row in cursor.fetchall()]
        
        if "debug_info" not in history_columns:
            try:
                cursor.execute("ALTER TABLE search_history ADD COLUMN debug_info TEXT")
            except sqlite3.OperationalError:
                pass

        if "result_items" not in history_columns:
            try:
                cursor.execute("ALTER TABLE search_history ADD COLUMN result_items TEXT")
            except sqlite3.OperationalError:
                pass
    
    def add_document(
        self,
        doc_id: str,
        name: str,
        file_path: str,
        file_type: str,
        file_size: int,
        status: str = "pending",
        folder_id: Optional[str] = None
    ) -> bool:
        """Add a new document"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO documents 
                (id, name, file_path, file_type, file_size, folder_id, status, added_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (doc_id, name, file_path, file_type, file_size, folder_id, status, datetime.now()))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get a document by ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_documents(self) -> List[Dict]:
        """Get all documents"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM documents ORDER BY added_at DESC")
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def update_document_status(
        self,
        doc_id: str,
        status: str,
        progress: Optional[int] = None,
        error_message: Optional[str] = None
    ) -> bool:
        """Update document status"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            if status == "completed":
                cursor.execute("""
                    UPDATE documents 
                    SET status = ?, progress = ?, completed_at = ?, error_message = ?
                    WHERE id = ?
                """, (status, progress or 100, datetime.now(), error_message, doc_id))
            else:
                cursor.execute("""
                    UPDATE documents 
                    SET status = ?, progress = ?, error_message = ?
                    WHERE id = ?
                """, (status, progress, error_message, doc_id))
            
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def update_training_started(self, doc_id: str, started_at: datetime) -> bool:
        """Update training start time"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE documents 
                SET training_started_at = ?, status = 'training', progress = 0
                WHERE id = ?
            """, (started_at, doc_id))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def update_training_completed(
        self,
        doc_id: str,
        completed_at: datetime,
        duration_seconds: int,
        success: bool = True,
        error_message: Optional[str] = None
    ) -> bool:
        """Update training completion with duration"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            if success:
                cursor.execute("""
                    UPDATE documents 
                    SET status = 'completed', progress = 100, 
                        completed_at = ?, training_duration = ?
                    WHERE id = ?
                """, (completed_at, duration_seconds, doc_id))
            else:
                cursor.execute("""
                    UPDATE documents 
                    SET status = 'error', error_message = ?,
                        completed_at = ?, training_duration = ?
                    WHERE id = ?
                """, (error_message, completed_at, duration_seconds, doc_id))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            cursor.execute("DELETE FROM training_history WHERE document_id = ?", (doc_id,))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def add_search_history(
        self,
        history_id: str,
        query: str,
        title: str,
        answer: str,
        sources: List[Dict],
        debug_info: Optional[Dict] = None,
        result_items: Optional[List[Dict]] = None
    ) -> bool:
        """Add search history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        result_items_json = json.dumps(result_items) if result_items is not None else None
        try:
            cursor.execute("""
                INSERT INTO search_history 
                (id, query, title, answer, sources, debug_info, result_items, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                history_id, 
                query, 
                title, 
                answer, 
                json.dumps(sources), 
                json.dumps(debug_info) if debug_info else None,
                result_items_json,
                datetime.now()
            ))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def get_search_history_item(self, history_id: str) -> Optional[Dict]:
        """Get a specific search history item with debug info"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM search_history WHERE id = ?", (history_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            doc = dict(row)
            doc['sources'] = json.loads(doc['sources']) if doc.get('sources') else []
            doc['result_items'] = json.loads(doc['result_items']) if doc.get('result_items') else []
            if doc.get('debug_info'):
                doc['debug_info'] = json.loads(doc['debug_info'])
            return doc
        return None
    
    def get_search_history(self, limit: int = 100) -> List[Dict]:
        """Get search history"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM search_history 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        result = []
        for row in rows:
            doc = dict(row)
            doc['sources'] = json.loads(doc['sources']) if doc.get('sources') else []
            doc['result_items'] = json.loads(doc['result_items']) if doc.get('result_items') else []
            result.append(doc)
        
        return result
    
    def delete_search_history(self, history_id: str) -> bool:
        """Delete search history item"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM search_history WHERE id = ?", (history_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            return False
        finally:
            conn.close()
    
    def update_document_link_status(self, doc_id: str, is_broken: bool) -> bool:
        """Update document link status"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE documents 
                SET is_link_broken = ?, last_checked_at = ?
                WHERE id = ?
            """, (1 if is_broken else 0, datetime.now(), doc_id))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def update_document_file_hash(self, doc_id: str, file_hash: str) -> bool:
        """Update document file hash"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE documents 
                SET file_hash = ?, last_checked_at = ?
                WHERE id = ?
            """, (file_hash, datetime.now(), doc_id))
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def get_document_by_path(self, file_path: str) -> Optional[Dict]:
        """Get a document by file path"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM documents WHERE file_path = ?", (file_path,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_documents_needing_reindex(self) -> List[Dict]:
        """Get documents that need reindexing (status = 'changed')"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM documents 
            WHERE status = 'changed'
            ORDER BY last_checked_at DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_broken_links(self) -> List[Dict]:
        """Get documents with broken links"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM documents 
            WHERE is_link_broken = 1
            ORDER BY last_checked_at DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_stats(self) -> Dict:
        """Get statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM documents")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM documents WHERE status = 'completed'")
        completed = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM documents WHERE status = 'pending'")
        pending = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM documents WHERE status = 'training'")
        training = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM documents WHERE is_link_broken = 1")
        broken = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM documents WHERE status = 'changed'")
        changed = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT MAX(completed_at) FROM documents 
            WHERE status = 'completed' AND completed_at IS NOT NULL
        """)
        last_trained = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_documents": total,
            "completed_documents": completed,
            "pending_documents": pending,
            "training_documents": training,
            "broken_links": broken,
            "changed_documents": changed,
            "last_trained_at": last_trained if last_trained else None
        }
    
    # ========== Folder Management Methods ==========
    
    def create_folder(
        self,
        folder_id: str,
        name: str,
        parent_id: Optional[str] = None
    ) -> Dict:
        """
        Create a new folder
        
        Args:
            folder_id: Unique folder ID
            name: Folder name
            parent_id: Parent folder ID (None for root level)
            
        Returns:
            Created folder dict or raises exception
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Calculate depth
            depth = 0
            if parent_id:
                cursor.execute("SELECT depth FROM folders WHERE id = ?", (parent_id,))
                row = cursor.fetchone()
                if not row:
                    raise ValueError("Parent folder not found")
                parent_depth = row[0]
                depth = parent_depth + 1
                
                # Check max depth (3 levels: 0, 1, 2)
                if depth > 2:
                    raise ValueError("Maximum folder depth (3 levels) exceeded")
            
            now = datetime.now()
            cursor.execute("""
                INSERT INTO folders (id, name, parent_id, depth, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (folder_id, name, parent_id, depth, now, now))
            conn.commit()
            
            return {
                "id": folder_id,
                "name": name,
                "parent_id": parent_id,
                "depth": depth,
                "created_at": now.isoformat(),
                "updated_at": now.isoformat()
            }
        finally:
            conn.close()
    
    def get_folder(self, folder_id: str) -> Optional[Dict]:
        """Get a folder by ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM folders WHERE id = ?", (folder_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_folders(self) -> List[Dict]:
        """Get all folders"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM folders ORDER BY depth, name")
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_folder_tree(self) -> List[Dict]:
        """
        Get folders as a tree structure
        
        Returns:
            List of root folders with nested children
        """
        all_folders = self.get_all_folders()
        
        # Build tree structure
        folder_map = {f["id"]: {**f, "children": []} for f in all_folders}
        root_folders = []
        
        for folder in all_folders:
            if folder["parent_id"] is None:
                root_folders.append(folder_map[folder["id"]])
            else:
                parent = folder_map.get(folder["parent_id"])
                if parent:
                    parent["children"].append(folder_map[folder["id"]])
        
        return root_folders
    
    def update_folder(self, folder_id: str, name: str) -> bool:
        """Update folder name"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE folders SET name = ?, updated_at = ?
                WHERE id = ?
            """, (name, datetime.now(), folder_id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            return False
        finally:
            conn.close()
    
    def get_folder_info(self, folder_id: str) -> Dict:
        """
        Get folder info including subfolder and document counts (recursive)
        
        Returns:
            Dict with subfolder_count and document_count
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all descendant folder IDs recursively
        def get_descendant_ids(fid: str) -> List[str]:
            cursor.execute("SELECT id FROM folders WHERE parent_id = ?", (fid,))
            children = [row[0] for row in cursor.fetchall()]
            descendants = list(children)
            for child_id in children:
                descendants.extend(get_descendant_ids(child_id))
            return descendants
        
        descendant_ids = get_descendant_ids(folder_id)
        all_folder_ids = [folder_id] + descendant_ids
        
        # Count subfolders (excluding the folder itself)
        subfolder_count = len(descendant_ids)
        
        # Count documents in all folders
        placeholders = ",".join("?" * len(all_folder_ids))
        cursor.execute(f"""
            SELECT COUNT(*) FROM documents 
            WHERE folder_id IN ({placeholders})
        """, all_folder_ids)
        document_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "subfolder_count": subfolder_count,
            "document_count": document_count
        }
    
    def delete_folder(self, folder_id: str) -> Dict:
        """
        Delete a folder and all its contents recursively
        
        Returns:
            Dict with deleted folder IDs and document IDs
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all descendant folder IDs recursively
        def get_descendant_ids(fid: str) -> List[str]:
            cursor.execute("SELECT id FROM folders WHERE parent_id = ?", (fid,))
            children = [row[0] for row in cursor.fetchall()]
            descendants = list(children)
            for child_id in children:
                descendants.extend(get_descendant_ids(child_id))
            return descendants
        
        descendant_ids = get_descendant_ids(folder_id)
        all_folder_ids = [folder_id] + descendant_ids
        
        # Get all document IDs in these folders
        placeholders = ",".join("?" * len(all_folder_ids))
        cursor.execute(f"""
            SELECT id, file_path FROM documents 
            WHERE folder_id IN ({placeholders})
        """, all_folder_ids)
        documents = cursor.fetchall()
        document_ids = [row[0] for row in documents]
        document_paths = [row[1] for row in documents]
        
        try:
            # Delete documents
            if document_ids:
                doc_placeholders = ",".join("?" * len(document_ids))
                cursor.execute(f"DELETE FROM documents WHERE id IN ({doc_placeholders})", document_ids)
                cursor.execute(f"DELETE FROM training_history WHERE document_id IN ({doc_placeholders})", document_ids)
            
            # Delete folders (children first, then parent)
            for fid in reversed(all_folder_ids):
                cursor.execute("DELETE FROM folders WHERE id = ?", (fid,))
            
            conn.commit()
            
            return {
                "deleted_folder_ids": all_folder_ids,
                "deleted_document_ids": document_ids,
                "deleted_document_paths": document_paths
            }
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def get_documents_by_folder(self, folder_id: Optional[str] = None) -> List[Dict]:
        """
        Get documents in a specific folder
        
        Args:
            folder_id: Folder ID (None for documents without folder)
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if folder_id is None:
            cursor.execute("""
                SELECT * FROM documents 
                WHERE folder_id IS NULL
                ORDER BY added_at DESC
            """)
        else:
            cursor.execute("""
                SELECT * FROM documents 
                WHERE folder_id = ?
                ORDER BY added_at DESC
            """, (folder_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def move_documents(self, document_ids: List[str], target_folder_id: Optional[str]) -> bool:
        """
        Move documents to a different folder
        
        Args:
            document_ids: List of document IDs to move
            target_folder_id: Target folder ID (None for root/no folder)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Verify target folder exists if specified
            if target_folder_id:
                cursor.execute("SELECT id FROM folders WHERE id = ?", (target_folder_id,))
                if not cursor.fetchone():
                    raise ValueError("Target folder not found")
            
            placeholders = ",".join("?" * len(document_ids))
            cursor.execute(f"""
                UPDATE documents SET folder_id = ?
                WHERE id IN ({placeholders})
            """, [target_folder_id] + document_ids)
            
            conn.commit()
            return True
        except Exception:
            return False
        finally:
            conn.close()
    
    def delete_documents_batch(self, document_ids: List[str]) -> Dict:
        """
        Delete multiple documents
        
        Returns:
            Dict with deleted document IDs and their file paths
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get file paths before deleting
        placeholders = ",".join("?" * len(document_ids))
        cursor.execute(f"""
            SELECT id, file_path FROM documents 
            WHERE id IN ({placeholders})
        """, document_ids)
        documents = cursor.fetchall()
        deleted_paths = {row[0]: row[1] for row in documents}
        
        try:
            cursor.execute(f"DELETE FROM documents WHERE id IN ({placeholders})", document_ids)
            cursor.execute(f"DELETE FROM training_history WHERE document_id IN ({placeholders})", document_ids)
            conn.commit()
            
            return {
                "deleted_document_ids": list(deleted_paths.keys()),
                "deleted_document_paths": list(deleted_paths.values())
            }
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def clear_all(self) -> Dict:
        """
        Delete all documents, folders, training history, and search history
        
        Returns:
            Dictionary with deletion results
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get counts before deletion
            cursor.execute("SELECT COUNT(*) FROM documents")
            doc_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM folders")
            folder_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM training_history")
            training_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM search_history")
            search_count = cursor.fetchone()[0]
            
            # Delete all data
            cursor.execute("DELETE FROM training_history")
            cursor.execute("DELETE FROM search_history")
            cursor.execute("DELETE FROM documents")
            cursor.execute("DELETE FROM folders")
            
            conn.commit()
            
            return {
                "deleted_documents": doc_count,
                "deleted_folders": folder_count,
                "deleted_training_history": training_count,
                "deleted_search_history": search_count
            }
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
