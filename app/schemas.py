from datetime import datetime
from typing import Any, Optional, List
from pydantic import BaseModel, ConfigDict, Field
from app.models import Module, Role, LifecycleStage, Priority


class OrganizationCreate(BaseModel):
    name: str
    code: str
    type: str
    parent_id: Optional[int] = None


class OrganizationOut(OrganizationCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    email: str
    role: Role = Role.PUBLIC_USER
    org_id: Optional[int] = None
    full_name: Optional[str] = None
    locale: str = "ms"


class UserOut(UserCreate):
    id: int
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class EventTypeCreate(BaseModel):
    module: Module
    name: str
    category: str
    priority_default: Priority = Priority.MEDIUM
    sla_minutes: Optional[int] = None
    requires_authorization: bool = True


class EventTypeOut(EventTypeCreate):
    id: int
    active: bool
    model_config = ConfigDict(from_attributes=True)


class EventCreate(BaseModel):
    event_type_id: Optional[int] = None
    module: Module
    priority: Priority = Priority.MEDIUM
    lat: Optional[float] = None
    lon: Optional[float] = None
    location_text: Optional[str] = None
    impact_radius_meters: Optional[int] = None
    description: str
    source: str = "public"


class EventUnderstand(BaseModel):
    ai_summary: Optional[str] = None
    ai_category: Optional[str] = None
    ai_duplicate_of_id: Optional[int] = None
    priority: Optional[Priority] = None
    impact_radius_meters: Optional[int] = None
    ai_confidence: Optional[float] = None


class EventAuthorize(BaseModel):
    approved: bool = True
    note: Optional[str] = None
    assigned_org_id: Optional[int] = None
    assigned_user_id: Optional[int] = None
    sop_id: Optional[int] = None


class EventAction(BaseModel):
    action_taken: str
    result: Optional[str] = None


class EventReview(BaseModel):
    sla_met: Optional[bool] = None
    improvement_note: Optional[str] = None


class EventOut(BaseModel):
    id: int
    reference_no: str
    event_type_id: Optional[int]
    module: Module
    status: LifecycleStage
    priority: Priority
    lat: Optional[float]
    lon: Optional[float]
    location_text: Optional[str]
    impact_radius_meters: Optional[int]
    description: str
    ai_summary: Optional[str]
    ai_category: Optional[str]
    ai_duplicate_of_id: Optional[int]
    ai_confidence: Optional[float]
    source: Optional[str]
    reported_by_user_id: Optional[int]
    assigned_org_id: Optional[int]
    assigned_user_id: Optional[int]
    sop_id: Optional[int]
    human_confirmed: bool
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)


class EventStageLogOut(BaseModel):
    id: int
    event_id: int
    from_stage: Optional[LifecycleStage]
    to_stage: LifecycleStage
    actor_user_id: Optional[int]
    actor_role: Optional[str]
    note: Optional[str]
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)


class AuditLogOut(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    resource: str
    resource_id: Optional[str]
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)


class NotificationOut(BaseModel):
    id: int
    title: Optional[str]
    body: Optional[str]
    status: Optional[str]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class FeedbackCreate(BaseModel):
    event_id: int
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None
    category: Optional[str] = "satisfaction"


class FeedbackOut(FeedbackCreate):
    id: int
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class SOPOut(BaseModel):
    id: int
    name: str
    steps: list
    version: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)
