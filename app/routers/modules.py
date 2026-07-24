from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas
from app.core.auth import get_current_user, CurrentUser, require_role, Role

router = APIRouter()


@router.get("/{module}/event-types", response_model=List[schemas.EventTypeOut])
def module_event_types(
    module: schemas.Module,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """返回某模块下已启用的事件类型。"""
    return (
        db.query(models.EventType)
        .filter(models.EventType.module == module, models.EventType.active == True)
        .all()
    )


@router.get("/{module}/events", response_model=List[schemas.EventOut])
def module_events(
    module: schemas.Module,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """返回某模块下的事件列表（按创建时间倒序）。"""
    return (
        db.query(models.Event)
        .filter(models.Event.module == module)
        .order_by(models.Event.created_at.desc())
        .all()
    )


@router.get("/{module}/resources")
def module_resources(
    module: schemas.Module,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """返回某模块关联的城市资源（停车、路灯、公厕、避难点等）。"""
    return db.query(models.Resource).filter(models.Resource.module == module).all()


@router.get("/{module}/analytics")
def module_analytics(
    module: schemas.Module,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.GOV_ADMIN)),
):
    """返回某模块的运营分析指标（按状态分布）。"""
    total = db.query(models.Event).filter(models.Event.module == module).count()
    by_status = {}
    for s in models.LifecycleStage:
        by_status[s.value] = (
            db.query(models.Event)
            .filter(models.Event.module == module, models.Event.status == s)
            .count()
        )
    return {"module": module.value, "total_events": total, "by_status": by_status}
