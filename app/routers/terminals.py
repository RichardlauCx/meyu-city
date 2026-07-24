from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas
from app.core.auth import get_current_user, require_role, Role, CurrentUser
from app.core.workflow import advance_event
from app.core.audit import log_action

router = APIRouter()


# 1. 政府管理端 (Gov Admin)
@router.get("/gov-admin/dashboard")
def gov_dashboard(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.GOV_ADMIN)),
):
    total = db.query(models.Event).count()
    by_status = {}
    for s in models.LifecycleStage:
        by_status[s.value] = db.query(models.Event).filter(models.Event.status == s).count()
    by_module = {}
    for m in models.Module:
        by_module[m.value] = db.query(models.Event).filter(models.Event.module == m).count()
    return {
        "total_events": total,
        "by_status": by_status,
        "by_module": by_module,
        "role": user.role.value,
    }


@router.get("/gov-admin/audit-logs", response_model=List[schemas.AuditLogOut])
def gov_audit_logs(
    limit: int = 100,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.GOV_ADMIN)),
):
    return (
        db.query(models.AuditLog)
        .order_by(models.AuditLog.timestamp.desc())
        .limit(limit)
        .all()
    )


@router.get("/gov-admin/users", response_model=List[schemas.UserOut])
def gov_users(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.GOV_ADMIN)),
):
    return db.query(models.User).all()


# 2. 工作人员端 (Staff Operator)
@router.get("/staff/tasks", response_model=List[schemas.EventOut])
def staff_tasks(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.STAFF_OPERATOR)),
):
    return (
        db.query(models.Event)
        .filter(
            models.Event.assigned_user_id == user.id,
            models.Event.status.in_(
                [models.LifecycleStage.AUTHORIZED, models.LifecycleStage.ACTION]
            ),
        )
        .order_by(models.Event.priority.desc(), models.Event.created_at.desc())
        .all()
    )


@router.get("/staff/tasks/{event_id}/sop", response_model=schemas.SOPOut)
def staff_task_sop(
    event_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.STAFF_OPERATOR)),
):
    event = db.query(models.Event).get(event_id)
    if not event or event.assigned_user_id != user.id:
        raise HTTPException(status_code=403, detail="Not assigned to this task")
    sop = db.query(models.SOP).get(event.sop_id) if event.sop_id else None
    if not sop:
        raise HTTPException(status_code=404, detail="SOP not found")
    return sop


@router.post("/staff/tasks/{event_id}/complete")
def staff_complete(
    event_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.STAFF_OPERATOR)),
):
    event = db.query(models.Event).get(event_id)
    if not event or event.assigned_user_id != user.id:
        raise HTTPException(status_code=403, detail="Not assigned to this task")
    advance_event(
        db,
        event,
        models.LifecycleStage.FEEDBACK,
        user.id,
        user.role.value,
        note="Task completed by staff",
    )
    return {"ok": True}


# 3. 居民/游客端 (Public Services)
@router.post("/public/reports", response_model=schemas.EventOut)
def public_report(
    payload: schemas.EventCreate,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.PUBLIC_USER)),
):
    from app.routers.events import discover
    return discover(payload, db, user)


@router.get("/public/notifications", response_model=List[schemas.NotificationOut])
def public_notifications(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.PUBLIC_USER)),
):
    return db.query(models.Notification).filter(models.Notification.user_id == user.id).all()


@router.post("/public/feedback", response_model=schemas.FeedbackOut)
def public_feedback(
    payload: schemas.FeedbackCreate,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.PUBLIC_USER)),
):
    fb = models.Feedback(**payload.model_dump())
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return fb


# 4. 合作机构端 (Partner Portal)
@router.get("/partner/resources")
def partner_resources(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.PARTNER_USER)),
):
    return db.query(models.Resource).filter(
        models.Resource.owner_org_id == user.org_id
    ).all()


@router.post("/partner/resources/{resource_id}/status")
def partner_resource_status(
    resource_id: int,
    status: str,
    current_load: int | None = None,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.PARTNER_USER)),
):
    resource = db.query(models.Resource).get(resource_id)
    if not resource or resource.owner_org_id != user.org_id:
        raise HTTPException(status_code=403, detail="Not owner")
    resource.status = status
    if current_load is not None:
        resource.current_load = current_load
    db.commit()
    db.refresh(resource)
    return resource
