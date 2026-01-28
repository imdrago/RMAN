"""
Document management routes
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import os
import uuid
from pathlib import Path

from api_server.services.document_db import DocumentDB
from api_server.services.rag_service import RAGService
from api_server.services.link_validator import LinkValidator

router = APIRouter()
document_db = DocumentDB()
rag_service = RAGService()
link_validator = LinkValidator(document_db)


class DocumentResponse(BaseModel):
    id: str
    name: str
    file_path: str
    file_type: str
    file_size: int
    folder_id: str | None = None
    status: str
    progress: int | None = None
    added_at: str
    completed_at: str | None = None
    training_started_at: str | None = None
    training_duration: int | None = None  # 초 단위
    is_link_broken: bool = False
    file_hash: str | None = None


class AddDocumentsRequest(BaseModel):
    file_paths: List[str]
    folder_id: Optional[str] = None
    auto_start: bool = True


class AddFolderRequest(BaseModel):
    folder_path: str
    max_files: int = 10
    auto_start: bool = True


class MoveDocumentsRequest(BaseModel):
    document_ids: List[str]
    target_folder_id: Optional[str] = None


class BatchDeleteRequest(BaseModel):
    document_ids: List[str]


class BatchDeleteResponse(BaseModel):
    deleted_document_ids: List[str]
    deleted_document_paths: List[str]


@router.get("", response_model=List[DocumentResponse])
async def get_documents(folder_id: Optional[str] = None):
    """
    Get documents. 
    If folder_id is provided, returns documents in that folder.
    If folder_id is 'null' or 'none', returns documents without a folder.
    If folder_id is not provided, returns all documents.
    """
    try:
        if folder_id is not None:
            # Handle special case for null/none folder
            if folder_id.lower() in ('null', 'none'):
                docs = document_db.get_documents_by_folder(None)
            else:
                docs = document_db.get_documents_by_folder(folder_id)
        else:
            docs = document_db.get_all_documents()
        
        return [
            DocumentResponse(
                id=d["id"],
                name=d["name"],
                file_path=d["file_path"],
                file_type=d["file_type"],
                file_size=d["file_size"],
                folder_id=d.get("folder_id"),
                status=d["status"],
                progress=d.get("progress"),
                added_at=d["added_at"],
                completed_at=d.get("completed_at"),
                training_started_at=d.get("training_started_at"),
                training_duration=d.get("training_duration"),
                is_link_broken=bool(d.get("is_link_broken", 0)),
                file_hash=d.get("file_hash")
            )
            for d in docs
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve documents: {str(e)}")


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """Get a specific document"""
    doc = document_db.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return DocumentResponse(
        id=doc["id"],
        name=doc["name"],
        file_path=doc["file_path"],
        file_type=doc["file_type"],
        file_size=doc["file_size"],
        folder_id=doc.get("folder_id"),
        status=doc["status"],
        progress=doc.get("progress"),
        added_at=doc["added_at"],
        completed_at=doc.get("completed_at"),
        training_started_at=doc.get("training_started_at"),
        training_duration=doc.get("training_duration"),
        is_link_broken=bool(doc.get("is_link_broken", 0)),
        file_hash=doc.get("file_hash")
    )


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete a document (metadata only, does not delete the file)"""
    try:
        doc = document_db.get_document(document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # 파일은 삭제하지 않음 (원본 위치 유지)
        # 데이터베이스에서만 삭제
        document_db.delete_document(document_id)
        
        return {"message": "Document deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")


@router.get("/{document_id}/status")
async def get_document_status(document_id: str):
    """Get document training status"""
    doc = document_db.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"status": doc["status"], "progress": doc.get("progress", 0)}


@router.post("/validate-links")
async def validate_all_links():
    """모든 문서의 링크 검증"""
    results = link_validator.validate_all_links()
    return results


@router.get("/{document_id}/link-status")
async def get_link_status(document_id: str):
    """문서의 링크 상태 조회"""
    doc = document_db.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    file_path = Path(doc["file_path"])
    file_exists = file_path.exists() and file_path.is_file()
    
    return {
        "is_broken": not file_exists,
        "file_path": doc["file_path"],
        "file_exists": file_exists,
        "last_checked": doc.get("last_checked_at")
    }


@router.get("/broken-links")
async def get_broken_links():
    """링크가 깨진 문서 목록"""
    docs = document_db.get_broken_links()
    return {"documents": docs, "count": len(docs)}


@router.get("/changed-files")
async def get_changed_files():
    """내용이 변경된 파일 목록"""
    docs = document_db.get_documents_needing_reindex()
    return {"documents": docs, "count": len(docs)}


@router.post("/add-from-paths")
async def add_documents_from_paths(
    request: AddDocumentsRequest,
    background_tasks: BackgroundTasks
):
    """파일 경로 목록으로 문서 추가 (폴더에 추가 가능)"""
    try:
        added_documents = []
        
        # 폴더 존재 확인
        if request.folder_id:
            folder = document_db.get_folder(request.folder_id)
            if not folder:
                raise HTTPException(status_code=400, detail="Target folder not found")
        
        for file_path in request.file_paths:
            path = Path(file_path)
            
            # 파일 존재 확인
            if not path.exists() or not path.is_file():
                continue
            
            # 파일 확장자 확인
            ext = path.suffix.lower().lstrip('.')
            supported_extensions = {'pdf', 'txt', 'md', 'docx', 'doc', 'xlsx', 'xls', 'pptx', 'ppt'}
            if ext not in supported_extensions:
                continue
            
            # 파일 메타데이터 수집
            stat = path.stat()
            file_size = stat.st_size
            file_name = path.name
            
            # 중복 확인 (같은 경로의 문서가 이미 있는지)
            existing_docs = document_db.get_all_documents()
            if any(d.get("file_path") == str(path.absolute()) for d in existing_docs):
                continue  # 이미 등록된 파일은 스킵
            
            # 문서 ID 생성
            doc_id = str(uuid.uuid4())
            
            # 데이터베이스에 추가 (folder_id 포함)
            success = document_db.add_document(
                doc_id=doc_id,
                name=file_name,
                file_path=str(path.absolute()),
                file_type=ext,
                file_size=file_size,
                status="pending",
                folder_id=request.folder_id
            )
            
            if success:
                doc = document_db.get_document(doc_id)
                if doc:
                    added_documents.append({
                        "id": doc["id"],
                        "name": doc["name"],
                        "file_path": doc["file_path"],
                        "file_type": doc["file_type"],
                        "file_size": doc["file_size"],
                        "folder_id": doc.get("folder_id"),
                        "status": doc["status"],
                        "progress": doc.get("progress"),
                        "added_at": doc["added_at"],
                        "completed_at": doc.get("completed_at"),
                        "is_link_broken": bool(doc.get("is_link_broken", 0)),
                        "file_hash": doc.get("file_hash")
                    })
        
        # 자동 학습 시작
        if request.auto_start and added_documents:
            document_ids = [d["id"] for d in added_documents]
            background_tasks.add_task(_start_training_background, document_ids)
        
        return {
            "documents": added_documents,
            "count": len(added_documents)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add documents: {str(e)}")


@router.post("/add-from-folder")
async def add_documents_from_folder(
    request: AddFolderRequest,
    background_tasks: BackgroundTasks
):
    """폴더에서 파일 목록을 읽어서 문서로 등록"""
    try:
        folder = Path(request.folder_path)
        
        # 폴더 존재 확인
        if not folder.exists() or not folder.is_dir():
            raise HTTPException(status_code=400, detail="Invalid folder path")
        
        # 지원되는 확장자
        supported_extensions = {'.pdf', '.txt', '.md', '.docx', '.doc', 
                               '.xlsx', '.xls', '.pptx', '.ppt'}
        
        added_documents = []
        existing_paths = {d.get("file_path") for d in document_db.get_all_documents()}
        
        # 폴더에서 파일 검색
        for root, dirs, filenames in os.walk(folder):
            if len(added_documents) >= request.max_files:
                break
            
            for filename in filenames:
                if len(added_documents) >= request.max_files:
                    break
                
                file_path = Path(root) / filename
                ext = file_path.suffix.lower()
                
                if ext in supported_extensions:
                    # 중복 확인
                    abs_path = str(file_path.absolute())
                    if abs_path in existing_paths:
                        continue
                    
                    # 파일 메타데이터 수집
                    try:
                        stat = file_path.stat()
                        file_size = stat.st_size
                        
                        # 문서 ID 생성
                        doc_id = str(uuid.uuid4())
                        
                        # 데이터베이스에 추가
                        success = document_db.add_document(
                            doc_id=doc_id,
                            name=filename,
                            file_path=abs_path,
                            file_type=ext.lstrip('.'),
                            file_size=file_size,
                            status="pending"
                        )
                        
                        if success:
                            doc = document_db.get_document(doc_id)
                            if doc:
                                added_documents.append({
                                    "id": doc["id"],
                                    "name": doc["name"],
                                    "file_path": doc["file_path"],
                                    "file_type": doc["file_type"],
                                    "file_size": doc["file_size"],
                                    "status": doc["status"],
                                    "progress": doc.get("progress"),
                                    "added_at": doc["added_at"],
                                    "completed_at": doc.get("completed_at"),
                                    "is_link_broken": bool(doc.get("is_link_broken", 0)),
                                    "file_hash": doc.get("file_hash")
                                })
                                existing_paths.add(abs_path)
                    except Exception as e:
                        # 개별 파일 처리 실패는 로그만 남기고 계속 진행
                        print(f"Failed to add file {file_path}: {e}")
                        continue
        
        # 자동 학습 시작
        if request.auto_start and added_documents:
            document_ids = [d["id"] for d in added_documents]
            background_tasks.add_task(_start_training_background, document_ids)
        
        return {
            "documents": added_documents,
            "count": len(added_documents)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add documents from folder: {str(e)}")


@router.put("/move")
async def move_documents(request: MoveDocumentsRequest):
    """
    문서를 다른 폴더로 이동
    
    Note: 학습된 문서의 벡터 DB 데이터는 그대로 유지됩니다.
    (file_path 메타데이터는 변경되지 않으므로 재인덱싱 불필요)
    """
    try:
        # 대상 폴더 존재 확인
        if request.target_folder_id:
            folder = document_db.get_folder(request.target_folder_id)
            if not folder:
                raise HTTPException(status_code=400, detail="Target folder not found")
        
        # 문서 존재 확인
        for doc_id in request.document_ids:
            doc = document_db.get_document(doc_id)
            if not doc:
                raise HTTPException(status_code=404, detail=f"Document {doc_id} not found")
        
        success = document_db.move_documents(
            document_ids=request.document_ids,
            target_folder_id=request.target_folder_id
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to move documents")
        
        return {
            "message": f"Successfully moved {len(request.document_ids)} documents",
            "moved_count": len(request.document_ids)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to move documents: {str(e)}")


@router.delete("/batch", response_model=BatchDeleteResponse)
async def delete_documents_batch(request: BatchDeleteRequest):
    """
    문서 일괄 삭제
    
    Note: 벡터 DB에서 해당 문서의 청크도 함께 삭제됩니다.
    원본 파일은 삭제되지 않습니다.
    """
    try:
        # 문서 존재 확인 및 file_path 수집
        docs_to_delete = []
        for doc_id in request.document_ids:
            doc = document_db.get_document(doc_id)
            if doc:
                docs_to_delete.append(doc)
        
        if not docs_to_delete:
            raise HTTPException(status_code=404, detail="No valid documents found")
        
        # 벡터 DB에서 문서 청크 삭제
        for doc in docs_to_delete:
            try:
                rag_service.delete_document_from_vector_db(doc["file_path"])
            except Exception as e:
                # 벡터 DB 삭제 실패해도 계속 진행
                print(f"Warning: Failed to delete from vector DB: {e}")
        
        # 데이터베이스에서 문서 삭제
        result = document_db.delete_documents_batch([d["id"] for d in docs_to_delete])
        
        return BatchDeleteResponse(
            deleted_document_ids=result["deleted_document_ids"],
            deleted_document_paths=result["deleted_document_paths"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete documents: {str(e)}")


@router.post("/reset-vector-db")
async def reset_vector_db():
    """
    벡터DB 및 ChromaDB 초기화
    
    모든 벡터 데이터를 삭제하고 현재 설정된 임베딩 모델에 맞는 차원으로 
    새 컬렉션을 생성합니다.
    
    주의: 이 작업은 되돌릴 수 없습니다. 모든 인덱싱된 문서가 삭제됩니다.
    """
    try:
        result = rag_service.clear_vector_db()
        
        if result["success"]:
            return {
                "message": result["message"],
                "deleted_count": result["deleted_count"],
                "current_count": result["current_count"],
                "embedding_dimension": result["embedding_dimension"],
                "embedding_model": result["embedding_model"]
            }
        else:
            raise HTTPException(status_code=500, detail=result["message"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset vector DB: {str(e)}")


@router.post("/reset-all-databases")
async def reset_all_databases():
    """
    모든 데이터베이스 초기화 (벡터DB + 문서 메타데이터 DB)
    
    벡터DB와 문서 메타데이터를 모두 삭제합니다.
    
    주의: 이 작업은 되돌릴 수 없습니다. 모든 데이터가 삭제됩니다.
    """
    try:
        # Clear vector DB
        vector_result = rag_service.clear_vector_db()
        
        # Clear document metadata DB
        metadata_result = document_db.clear_all()
        
        return {
            "message": "All databases cleared successfully",
            "vector_db": {
                "deleted_count": vector_result.get("deleted_count", 0),
                "embedding_dimension": vector_result.get("embedding_dimension"),
                "embedding_model": vector_result.get("embedding_model")
            },
            "metadata_db": {
                "deleted_documents": metadata_result["deleted_documents"],
                "deleted_folders": metadata_result["deleted_folders"],
                "deleted_training_history": metadata_result["deleted_training_history"],
                "deleted_search_history": metadata_result["deleted_search_history"]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset all databases: {str(e)}")


@router.post("/{document_id}/reindex")
async def reindex_document(document_id: str, background_tasks: BackgroundTasks):
    """문서 재인덱싱 (파일이 변경된 경우)"""
    doc = document_db.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # 상태를 pending으로 변경하여 재학습 대기열에 추가
    document_db.update_document_status(document_id, status="pending")
    
    # 자동으로 학습 시작
    background_tasks.add_task(
        _start_training_background,
        [document_id]
    )
    
    return {"message": "Document queued for reindexing"}


async def _start_training_background(document_ids: List[str]):
    """백그라운드에서 학습 시작"""
    from api_server.services.document_db import DocumentDB
    from api_server.services.rag_service import RAGService
    from api_server.websocket.training import manager
    import asyncio
    import concurrent.futures
    
    db = DocumentDB()
    rag = RAGService()
    
    docs = [db.get_document(doc_id) for doc_id in document_ids]
    docs = [d for d in docs if d and d["status"] == "pending"]
    
    if not docs:
        return
    
    for doc in docs:
        try:
            await manager.broadcast({
                "type": "training_update",
                "document": doc["name"],
                "progress": 0
            })
            
            db.update_document_status(doc["id"], "training", progress=0)
            
            # Index document (synchronous operation, run in thread pool)
            loop = asyncio.get_event_loop()
            with concurrent.futures.ThreadPoolExecutor() as executor:
                success = await loop.run_in_executor(
                    executor, rag.index_document, doc["file_path"]
                )
            
            if success:
                db.update_document_status(doc["id"], "completed", progress=100)
                await manager.broadcast({
                    "type": "document_completed",
                    "document": doc["name"]
                })
            else:
                db.update_document_status(doc["id"], "error", error_message="Training failed")
        except Exception as e:
            db.update_document_status(doc["id"], "error", error_message=str(e))
