"""
Finalized Document upload and processing module with MySQL Integration.
Fulfills Requirements 2, 3, 4, and 7.
Fixed: Path alignment for vector persistence and user_id mapping.
"""

import os
import tempfile
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Internal Imports
from rag.retriever_setup import retriever_chain
from tools.common_tools import enhance_description_with_llm
from models.sql_models import Document, ActivityLog

async def process_document_upload(
    description: str, 
    file: UploadFile, 
    db: AsyncSession, 
    user_id: int
):
    """
    Process and upload a document for RAG with MySQL metadata storage.
    Fulfills Requirements 2, 3, 4, and 7.
    """
    filename = file.filename
    
    # 1. Validation: Ensure supported file types (Requirement 3)
    if not (filename.lower().endswith(".pdf") or filename.lower().endswith(".txt")):
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Only PDF and TXT are allowed."
        )

    # 2. Secure File Handling via Temporary Storage
    # This prevents memory issues with large files and allows LangChain loaders to work
    file_bytes = await file.read()
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=os.path.splitext(filename)[1]
    ) as tmp_file:
        tmp_file.write(file_bytes)
        tmp_path = tmp_file.name

    # 3. Content Loading (Requirement 4 prep)
    try:
        if filename.lower().endswith(".pdf"):
            loader = PyPDFLoader(tmp_path)
        else:
            loader = TextLoader(tmp_path, encoding="utf-8")
        docs = loader.load()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file content: {e}")
    finally:
        # Clean up the temp file to prevent disk bloat
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

    # 4. Metadata Enhancement & MySQL Storage (Requirement 2 & 3)
    # Uses LLM to clean up user description for better retrieval context
    enhanced_desc = enhance_description_with_llm(description)
    
    new_doc = Document(
        filename=filename,
        metadata_info=enhanced_desc,
        uploaded_by=user_id
    )
    db.add(new_doc)

    # 5. Activity Logging (Requirement 7)
    # Mandatory: Track the upload action in the activity_logs table
    new_log = ActivityLog(
        user_id=user_id,
        action="Document Upload",
        details=f"File: {filename}" 
    )
    db.add(new_log)
    
    try:
        # Commit MySQL transaction
        await db.commit()
        await db.refresh(new_doc)
    except Exception as e:
        await db.rollback()
        print(f"Database Error: {e}") 
        raise HTTPException(status_code=500, detail="Database commit failed.")

    # 6. AI Processing (Vector Database - Requirement 4)
    # Split text into manageable chunks for semantic retrieval
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )
    chunks = splitter.split_documents(docs)
    
    # 7. Vector Persistence
    # Sends chunks to FAISS/Chroma via retriever_chain
    success = retriever_chain(chunks)
    
    if not success:
        # If vector indexing fails, we return a partial success 
        # because the SQL metadata is already committed.
        return {
            "status": "partial_success",
            "message": "Metadata saved to MySQL, but vector indexing failed.",
            "doc_id": new_doc.id
        }

    return {
        "status": "success",
        "message": f"Document '{filename}' successfully processed and indexed.",
        "doc_id": new_doc.id,
        "enhanced_description": enhanced_desc
    }