from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db import get_session
from utils.deps import get_current_user
from utils.roles import Role
from utils.analytics import run_admin_analytics
from utils.activity_logger import log_activity


router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/admin_analytics")
async def admin_dashboard(
    session: Session = Depends(get_session),
    current_user = Depends(get_current_user),
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")

    data = await run_admin_analytics(session)

    log_activity(
        session=session,
        action="viewed admin analytics",
        actor_id=current_user.id,
        entity_type="analytics",
        entity_id=0,
    )



    return data
