"""
API routes for Basic Analytics and Data Insights.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.mysql_config import get_db
from models.sql_models import Task, ActivityLog, User
from models.schemas import AnalyticsResponse
from api.auth import check_admin_role

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/", response_model=AnalyticsResponse)
async def get_analytics(
    db: AsyncSession = Depends(get_db), 
    admin: User = Depends(check_admin_role)
):
    """
    Returns mandatory analytics: Task distribution and Search trends.
    """
    # 1. Total Tasks count
    total_tasks = await db.scalar(select(func.count(Task.id))) or 0
    
    # 2. Completed vs Pending distribution
    completed = await db.scalar(
        select(func.count(Task.id)).where(Task.status == "Completed")
    ) or 0
    pending = total_tasks - completed
    
    # 3. Top 5 Searches aggregation
    search_query = (
        select(ActivityLog.action, func.count(ActivityLog.id).label("count"))
        .filter(ActivityLog.action.like("Search:%"))
        .group_by(ActivityLog.action)
        .order_by(func.count(ActivityLog.id).desc())
        .limit(5)
    )
    result = await db.execute(search_query)
    top_results = result.all()
    
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "top_searches": [
            {"query": row[0].replace("Search: ", ""), "count": row[1]} 
            for row in top_results
        ]
    }