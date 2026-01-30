import asyncio
from sqlalchemy.orm import Session
from sqlalchemy import func

from models.task import Task
from models.project import Project
from models.activity_log import ActivityLog
from models.user import User


async def task_completion_rate(session: Session):
    total = session.query(func.count(Task.id)).scalar()
    completed = (
        session.query(func.count(Task.id))
        .filter(Task.status == "done")
        .scalar()
    )

    rate = (completed / total * 100) if total else 0

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "completion_rate": round(rate, 2),
    }


async def project_progress(session: Session):
    projects = session.query(Project).all()
    result = []

    for project in projects:
        total = (
            session.query(func.count(Task.id))
            .filter(Task.project_id == project.id)
            .scalar()
        )

        done = (
            session.query(func.count(Task.id))
            .filter(
                Task.project_id == project.id,
                Task.status == "done",
            )
            .scalar()
        )

        progress = (done / total * 100) if total else 0

        result.append({
            "project_id": project.id,
            "project_name": project.name,
            "progress": round(progress, 2),
        })

    return result


async def user_activity(session: Session):
    rows = (
        session.query(
            ActivityLog.actor_id,
            func.count(ActivityLog.id).label("actions"),
        )
        .group_by(ActivityLog.actor_id)
        .all()
    )

    result = []
    for actor_id, count in rows:
        user = session.get(User, actor_id)
        result.append({
            "user_id": actor_id,
            "email": user.email if user else None,
            "actions": count,
        })

    return result


async def activity_log_overview(session: Session):
    logs = (
        session.query(ActivityLog)
        .order_by(ActivityLog.timestamp.desc())
        .all()
    )

    return [
        {
            "id": log.id,
            "action": log.action,
            "actor_id": log.actor_id,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "timestamp": log.timestamp,
        }
        for log in logs
    ]


async def run_admin_analytics(session: Session):
    (
        task_stats,
        project_stats,
        user_stats,
        activity_logs,
    ) = await asyncio.gather(
        task_completion_rate(session),
        project_progress(session),
        user_activity(session),
        activity_log_overview(session),
    )

    return {
        "task_completion": task_stats,
        "project_progress": project_stats,
        "user_activity": user_stats,
        "activity_logs": activity_logs,
    }
