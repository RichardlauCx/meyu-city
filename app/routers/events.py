import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas
from app.core.auth import get_current_user, CurrentUser, require_role, Role
from app.core.workflow import advance_event
from app.core.audit import log_action

router = APIRouter()


def _make_reference_no() -> str:
    return f"MEYU-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"


@router.post("/discover", response_model=schemas.EventOut)
def discover(
    payload: schemas.EventCreate,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """01 发现：接收公众/IoT/CCTV/合作伙伴上报，生成事件。"""
    event = models.Event(
        reference_no=_make_reference_no(),
        event_type_id=payload.event_type_id,
        module=payload.module,
        priority=payload.priority,
        lat=payload.lat,
        lon=payload.lon,
        location_text=payload.location_text,
        impact_radius_meters=payload.impact_radius_meters,
        description=payload.description,
        source=payload.source,
        reported_by_user_id=user.id,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    log_action(
        db,
        user.id,
        "discover",
        "event",
        str(event.id),
        {"reference_no": event.reference_no, "module": payload.module.value},
    )
    return event


@router.get("", response_model=List[schemas.EventOut])
def list_events(
    module: schemas.Module | None = None,
    status: schemas.LifecycleStage | None = None,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    q = db.query(models.Event)
    if module:
        q = q.filter(models.Event.module == module)
    if status:
        q = q.filter(models.Event.status == status)
    return q.order_by(models.Event.created_at.desc()).all()


@router.get("/{event_id}", response_model=schemas.EventOut)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    event = db.query(models.Event).get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.post("/{event_id}/understand", response_model=schemas.EventOut)
def understand(
    event_id: int,
    payload: schemas.EventUnderstand,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(
        require_role(Role.GOV_ADMIN, Role.STAFF_OPERATOR, Role.SYSTEM)
    ),
):
    """02 理解：AI 分类、去重、摘要、影响范围判断（人工可修改/拒绝）。"""
    event = db.query(models.Event).get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if payload.ai_summary is not None:
        event.ai_summary = payload.ai_summary
    if payload.ai_category is not None:
        event.ai_category = payload.ai_category
    if payload.ai_duplicate_of_id is not None:
        event.ai_duplicate_of_id = payload.ai_duplicate_of_id
    if payload.priority is not None:
        event.priority = payload.priority
    if payload.impact_radius_meters is not None:
        event.impact_radius_meters = payload.impact_radius_meters
    if payload.ai_confidence is not None:
        event.ai_confidence = payload.ai_confidence

    advance_event(
        db,
        event,
        models.LifecycleStage.UNDERSTOOD,
        user.id,
        user.role.value,
        note="AI understanding completed",
    )
    return event


@router.post("/{event_id}/authorize", response_model=schemas.EventOut)
def authorize(
    event_id: int,
    payload: schemas.EventAuthorize,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.GOV_ADMIN, Role.STAFF_OPERATOR)),
):
    """03 授权：责任人确认、派单、SOP 绑定。"""
    event = db.query(models.Event).get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if payload.approved:
        event.assigned_org_id = payload.assigned_org_id
        event.assigned_user_id = payload.assigned_user_id
        event.sop_id = payload.sop_id
        event.human_confirmed = True
        advance_event(
            db,
            event,
            models.LifecycleStage.AUTHORIZED,
            user.id,
            user.role.value,
            note=payload.note or "Authorized",
        )
    else:
        event.extra = {**(event.extra or {}), "rejected": True, "reject_note": payload.note}
        db.commit()

    return event


@router.post("/{event_id}/action", response_model=schemas.EventOut)
def action(
    event_id: int,
    payload: schemas.EventAction,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(
        require_role(Role.STAFF_OPERATOR, Role.PARTNER_USER, Role.GOV_ADMIN)
    ),
):
    """04 行动：工作人员执行任务并记录结果。"""
    event = db.query(models.Event).get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    meta = event.extra or {}
    meta["action_taken"] = payload.action_taken
    if payload.result:
        meta["action_result"] = payload.result
    event.extra = meta

    advance_event(
        db,
        event,
        models.LifecycleStage.ACTION,
        user.id,
        user.role.value,
        note=payload.action_taken,
    )
    return event


@router.post("/{event_id}/feedback", response_model=schemas.EventOut)
def feedback(
    event_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(
        require_role(Role.STAFF_OPERATOR, Role.GOV_ADMIN, Role.SYSTEM)
    ),
):
    """05 反馈：向公众/部门发送进度与结果通知。"""
    event = db.query(models.Event).get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    advance_event(
        db,
        event,
        models.LifecycleStage.FEEDBACK,
        user.id,
        user.role.value,
        note="Feedback notification sent",
    )
    return event


@router.post("/{event_id}/review", response_model=schemas.EventOut)
def review(
    event_id: int,
    payload: schemas.EventReview,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.GOV_ADMIN, Role.STAFF_OPERATOR)),
):
    """06 复盘：SLA 校验、SOP 改进、闭环归档。"""
    event = db.query(models.Event).get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    meta = event.extra or {}
    meta["review"] = {
        "sla_met": payload.sla_met,
        "improvement_note": payload.improvement_note,
    }
    event.extra = meta

    advance_event(
        db,
        event,
        models.LifecycleStage.REVIEW,
        user.id,
        user.role.value,
        note=payload.improvement_note,
    )
    return event
