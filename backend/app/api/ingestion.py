import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.qdrant import qdrant_service
from app.db.models import AuditLog
from app.api.auth import get_current_user, check_role
from app.services.document_parser import document_parser
from app.services.chunking import chunking_service
from app.services.embeddings import embedding_service
from app.models.schemas import FileUploadResponse
from app.core.logging import logger

router = APIRouter(prefix="/ingestion", tags=["Ingestion Pipeline"])

@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    tenant_id: str = Form("default"),
    chunking_strategy: str = Form("recursive"),  # "recursive" or "semantic"
    chunk_size: int = Form(1000),
    chunk_overlap: int = Form(200),
    db: AsyncSession = Depends(get_db),
    current_user: Any = Depends(get_current_user)  # Enforce authenticated ingestion
):
    """
    Ingests and parses corporate files, splits content recursively or semantically,
    generates 3072-dimensional vector embeddings, and indexes them into Qdrant.
    """
    logger.info(f"Ingestion triggered for file: '{file.filename}', Tenant: {tenant_id}, Strategy: {chunking_strategy}")
    
    try:
        file_bytes = await file.read()
        filename = file.filename
        
        # 1. Parse File Content based on suffix
        ext = filename.split(".")[-1].lower()
        parsed_text = ""
        
        if ext == "pdf":
            parsed_text = document_parser.parse_pdf(file_bytes)
        elif ext == "docx":
            parsed_text = document_parser.parse_docx(file_bytes)
        elif ext in ["md", "markdown", "txt"]:
            parsed_text = document_parser.parse_markdown(file_bytes)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file format '.{ext}'. Supported formats: PDF, DOCX, MD, TXT"
            )
            
        if not parsed_text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Document parsing yielded empty text content."
            )
            
        # 2. Slice Text into Chunks
        if chunking_strategy == "semantic":
            chunks = chunking_service.semantic_chunk_text(
                text=parsed_text,
                target_chunk_size=chunk_size
            )
        else:
            chunks = chunking_service.recursive_chunk_text(
                text=parsed_text,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            
        logger.info(f"Successfully sliced file into {len(chunks)} chunks.")
        
        # 3. Generate Embeddings & Upsert to Vector Database
        ids = []
        vectors = []
        payloads = []
        
        for idx, chunk in enumerate(chunks):
            chunk_id = str(uuid.uuid4())
            vector = embedding_service.get_embedding(chunk)
            
            ids.append(chunk_id)
            vectors.append(vector)
            payloads.append({
                "text": chunk,
                "tenant_id": tenant_id,
                "metadata": {
                    "source": filename,
                    "page": idx + 1,
                    "chunk_id": chunk_id,
                    "length": len(chunk)
                }
            })
            
        # Bulk Insert in Qdrant
        success = qdrant_service.insert_chunks(ids, vectors, payloads)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to index document vectors into Qdrant collection."
            )
            
        # 4. Log Audit Trail
        audit_details = {
            "filename": filename,
            "tenant_id": tenant_id,
            "chunks_count": len(chunks),
            "strategy": chunking_strategy
        }
        audit = AuditLog(
            user_id=current_user.id if hasattr(current_user, "id") else None,
            action="DOCUMENT_INGESTION",
            details=audit_details
        )
        db.add(audit)
        
        return FileUploadResponse(
            filename=filename,
            tenant_id=tenant_id,
            chunks_count=len(chunks),
            indexing_status="SUCCESS"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ingestion pipeline failed for file: {file.filename}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion pipeline error: {str(e)}"
        )


# Allow wildcard typing support for authorization checks
from typing import Any
