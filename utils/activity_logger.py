from sqlalchemy.orm import Session
from models.activity_log import ActivityLog


def log_activity(
    *,
    session: Session,
    action: str,
    actor_id: int,
    entity_type: str,
    entity_id: int,
):
    log = ActivityLog(
        action=action,
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
    )

    session.add(log)
    session.commit()
