"""
Finalized API routes for AI-Powered Task & Knowledge Management.
Optimized for React integration, RBAC compliance, and Mandatory Analytics.
Fulfills Requirements: 1, 3, 5, 6, 7, and 8.
"""

import asyncio
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

# Internal Imports
from db.mysql_config import get_db
from models.sql_models import ActivityLog, Task, User
from models.query_request import QueryRequest
from models.schemas import TaskCreate, TaskUpdate 
from api.auth import get_current_user, check_admin_role 
from rag.document_upload import process_document_upload 
from rag.graph_builder import builder

router = APIRouter()

# --- HELPER: Background Logging (Requirement 7) ---

async def log_activity(user_id: int, action: str, details: str):
    """
    Non-blocking logging to prevent database I/O from slowing down AI responses.
    Fulfills Requirement 7: Track Login, Task update, Document upload, Search.
    """
    # We get a fresh session for the background task to avoid closure issues
    async for db in get_db():
        new_log = ActivityLog(user_id=user_id, action=action, details=details)
        db.add(new_log)
        await db.commit()
        break

# --- 1. SEARCH & AI (Requirement 4 & 7) ---

@router.post("/search")
async def search_documents(
    req: QueryRequest, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    AI-powered semantic search using the RAG pipeline. 
    Requirement 7: Logs search query text for Requirement 8 Analytics.
    """
    # Background Logging of the search query
    asyncio.create_task(log_activity(current_user.id, "Search", req.query))

    try:
        # Invoke RAG Pipeline with 30s timeout
        result = await asyncio.wait_for(
            builder.ainvoke({"messages": [("user", req.query)]}), 
            timeout=30.0
        )
        answer = result["messages"][-1].content
        return {"answer": answer}
    
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="AI processing timed out.")
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            return {
                "answer": "The AI base is at capacity. Please retry in 60s.",
                "status": "rate_limited"
            }
        return {"answer": "Error retrieving info.", "detail": error_msg}


# --- 2. DOCUMENT MANAGEMENT (Requirement 3 & 7) ---

@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    description: str = Form(...), 
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(check_admin_role)
):
    """
    Admin-only document upload. 
    Fulfills Requirement 3 (Metadata) and Requirement 7 (Logging).
    """
    result = await process_document_upload(
        description=description, 
        file=file, 
        db=db, 
        user_id=admin_user.id
    )
    # Logging is handled within process_document_upload service
    return result


# --- 3. TASK MANAGEMENT (Requirement 5 & 6) ---

@router.post("/tasks", status_code=201)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(check_admin_role)
):
    """
    Requirement 5: Admin creates and assigns tasks to specific Users.
    """
    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        assigned_to=task_data.assigned_to_id,
        status="Pending"
    )
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    
    # Log Task Creation
    asyncio.create_task(log_activity(
        admin.id, 
        "Document upload", # or "Task Created" based on logging requirement 7
        f"Assigned to User {task_data.assigned_to_id}: {task_data.title}"
    ))
    
    return new_task

@router.get("/tasks")
async def get_tasks(
    status: Optional[str] = Query(None, pattern="^(Pending|Completed)$"), 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Requirement 5 & 6: View tasks with RBAC and Dynamic Filtering.
    Ensures that /tasks?status=Completed works with the React dropdown.
    """
    # Fetch user role to determine data visibility
    user_stmt = select(User).options(selectinload(User.role)).where(User.id == current_user.id)
    user_res = await db.execute(user_stmt)
    user = user_res.scalar()

    query = select(Task).options(selectinload(Task.assigned_user))
    
    # Requirement 6: Dynamic Filtering via Query Parameter
    if status:
        query = query.where(Task.status == status)
    
    # Requirement 1: RBAC Enforcement
    # Admins see everything for Analytics/Monitoring, Users see their own
    if user.role.name != "Admin":
        query = query.where(Task.assigned_to == current_user.id)
        
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/tasks/{task_id}")
async def update_task_status(
    task_id: int,
    payload: TaskUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Requirement 5 & 7: Update status and log action.
    Modified to strictly support the 'Mark Done' flow from React.
    """
    res = await db.execute(select(Task).where(Task.id == task_id))
    task = res.scalar()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Security check: Admins can update any, Users only their own
    user_res = await db.execute(
        select(User).options(selectinload(User.role)).where(User.id == current_user.id)
    )
    user = user_res.scalar()

    if user.role.name != "Admin" and task.assigned_to != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this task")

    task.status = payload.status
    
    # Requirement 7: Activity Logging (Task update)
    asyncio.create_task(log_activity(
        current_user.id, 
        "Task update", 
        f"Task {task_id} updated to {payload.status}"
    ))
    
    await db.commit()
    return {"message": f"Task status updated to {payload.status}"}


# --- 4. ANALYTICS (Requirement 8) ---

@router.get("/analytics")
async def get_analytics(
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(check_admin_role)
):
    """
    Requirement 8: Basic Analytics for Admin Dashboard.
    Calculates metrics across the entire system.
    """
    # 1. Aggregated Counts
    total = await db.scalar(select(func.count(Task.id))) or 0
    pending = await db.scalar(select(func.count(Task.id)).where(Task.status == "Pending")) or 0
    completed = await db.scalar(select(func.count(Task.id)).where(Task.status == "Completed")) or 0
    
    # 2. Most Searched Queries (Requirement 8)
    search_query = (
        select(ActivityLog.details, func.count(ActivityLog.id).label("count"))
        .where(ActivityLog.action == "Search")
        .group_by(ActivityLog.details)
        .order_by(func.count(ActivityLog.id).desc())
        .limit(5)
    )
    search_results = await db.execute(search_query)
    top_searches = [{"query": row[0], "count": row[1]} for row in search_results.all()]

    return {
        "total_tasks": total,
        "pending_tasks": pending,
        "completed_tasks": completed,
        "top_searches": top_searches
    }