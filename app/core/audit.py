import json
from typing import Any
from sqlalchemy.orm import Session
from app.models import AuditLog


def log_action(
    db: Session,
    user_id: int | None,
    action: str,
    resource: str,
    resource_id: str | None = None,
    detail: dict[str, Any] | None = None,
    ip: str | None = None,
    user_agent: str | None = None,
) -> AuditLog:
    """记录关键操作到审计日志，支持政府全链路审计要求。"""
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        resource_id=resource_id,
        detail=detail,
        ip=ip,
        user_agent=user_agent,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
