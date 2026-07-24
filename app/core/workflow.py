from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models import Event, EventStageLog, LifecycleStage

STAGE_ORDER = [
    LifecycleStage.DISCOVERED,
    LifecycleStage.UNDERSTOOD,
    LifecycleStage.AUTHORIZED,
    LifecycleStage.ACTION,
    LifecycleStage.FEEDBACK,
    LifecycleStage.REVIEW,
]


def can_transition(from_stage: LifecycleStage, to_stage: LifecycleStage) -> bool:
    try:
        return STAGE_ORDER.index(to_stage) > STAGE_ORDER.index(from_stage)
    except ValueError:
        return False


def advance_event(
    db: Session,
    event: Event,
    new_stage: LifecycleStage,
    actor_user_id: int | None,
    actor_role: str,
    note: str | None = None,
) -> Event:
    if not can_transition(event.status, new_stage):
        raise ValueError(
            f"Invalid transition from {event.status.value} to {new_stage.value}"
        )

    old_stage = event.status
    event.status = new_stage
    if new_stage == LifecycleStage.REVIEW and not event.resolved_at:
        event.resolved_at = datetime.now(timezone.utc)

    db.add(event)
    db.add(
        EventStageLog(
            event_id=event.id,
            from_stage=old_stage,
            to_stage=new_stage,
            actor_user_id=actor_user_id,
            actor_role=actor_role,
            note=note,
        )
    )
    db.commit()
    db.refresh(event)
    return event
