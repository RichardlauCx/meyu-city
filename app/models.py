from datetime import datetime, timezone
from enum import Enum as PyEnum
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    Enum as SQLEnum,
    Index,
)
from sqlalchemy.orm import relationship
from app.database import Base


class Module(PyEnum):
    AREA_GOVERNANCE = "area_governance"
    PARKING = "parking"
    PUBLIC_SAFETY = "public_safety"
    SMART_ROADS = "smart_roads"
    GOV_SERVICES = "gov_services"
    RELIGIOUS_MULTICULTURAL = "religious_multicultural"


class Role(PyEnum):
    GOV_ADMIN = "gov_admin"
    STAFF_OPERATOR = "staff_operator"
    PUBLIC_USER = "public_user"
    PARTNER_USER = "partner_user"
    SYSTEM = "system"


class LifecycleStage(PyEnum):
    DISCOVERED = "01_discovered"
    UNDERSTOOD = "02_understood"
    AUTHORIZED = "03_authorized"
    ACTION = "04_action"
    FEEDBACK = "05_feedback"
    REVIEW = "06_review"


class Priority(PyEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    code = Column(String(50), unique=True, nullable=False, index=True)
    type = Column(String(50), nullable=False)
    parent_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    extra = Column(JSON, default=dict)

    children = relationship("Organization", remote_side=[id])


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255))
    role = Column(SQLEnum(Role), default=Role.PUBLIC_USER, nullable=False)
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    full_name = Column(String(200))
    locale = Column(String(10), default="ms")
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    model_stop_authorized = Column(Boolean, default=False)

    organization = relationship("Organization")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    resource = Column(String(100), nullable=False)
    resource_id = Column(String(100))
    detail = Column(JSON)
    ip = Column(String(100))
    user_agent = Column(Text)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (Index("ix_audit_timestamp", "timestamp"),)


class EventType(Base):
    __tablename__ = "event_types"

    id = Column(Integer, primary_key=True)
    module = Column(SQLEnum(Module), nullable=False)
    name = Column(String(100), nullable=False)
    category = Column(String(100), nullable=False)
    priority_default = Column(SQLEnum(Priority), default=Priority.MEDIUM)
    sla_minutes = Column(Integer)
    data_schema = Column(JSON)
    requires_authorization = Column(Boolean, default=True)
    active = Column(Boolean, default=True)


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True)
    reference_no = Column(String(50), unique=True, nullable=False, index=True)
    event_type_id = Column(Integer, ForeignKey("event_types.id"), nullable=True)
    module = Column(SQLEnum(Module), nullable=False)
    status = Column(SQLEnum(LifecycleStage), default=LifecycleStage.DISCOVERED)
    priority = Column(SQLEnum(Priority), default=Priority.MEDIUM)
    lat = Column(Float)
    lon = Column(Float)
    location_text = Column(String(500))
    impact_radius_meters = Column(Integer)
    description = Column(Text, nullable=False)
    ai_summary = Column(Text)
    ai_category = Column(String(100))
    ai_duplicate_of_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    ai_confidence = Column(Float)
    source = Column(String(50))
    reported_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_org_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    assigned_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    sop_id = Column(Integer, ForeignKey("sops.id"), nullable=True)
    human_confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    resolved_at = Column(DateTime)
    extra = Column(JSON, default=dict)

    event_type = relationship("EventType")
    assigned_org = relationship("Organization", foreign_keys=[assigned_org_id])
    assigned_user = relationship("User", foreign_keys=[assigned_user_id])


class EventStageLog(Base):
    __tablename__ = "event_stage_logs"

    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, index=True)
    from_stage = Column(SQLEnum(LifecycleStage))
    to_stage = Column(SQLEnum(LifecycleStage), nullable=False)
    actor_user_id = Column(Integer, ForeignKey("users.id"))
    actor_role = Column(String(50))
    note = Column(Text)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class SOP(Base):
    __tablename__ = "sops"

    id = Column(Integer, primary_key=True)
    event_type_id = Column(Integer, ForeignKey("event_types.id"))
    name = Column(String(200), nullable=False)
    steps = Column(JSON, default=list)
    conditions = Column(JSON, default=dict)
    author_org_id = Column(Integer, ForeignKey("organizations.id"))
    version = Column(String(20), default="1.0")
    is_active = Column(Boolean, default=True)


class DutyMatrix(Base):
    __tablename__ = "duty_matrices"

    id = Column(Integer, primary_key=True)
    event_type_id = Column(Integer, ForeignKey("event_types.id"))
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    priority_min = Column(SQLEnum(Priority), default=Priority.LOW)
    priority_max = Column(SQLEnum(Priority), default=Priority.CRITICAL)
    sla_minutes = Column(Integer)
    escalation_org_id = Column(Integer, ForeignKey("organizations.id"))


class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True)
    resource_type = Column(String(100), nullable=False)
    name = Column(String(200), nullable=False)
    module = Column(SQLEnum(Module))
    lat = Column(Float)
    lon = Column(Float)
    status = Column(String(50), default="operational")
    capacity = Column(Integer)
    current_load = Column(Integer, default=0)
    owner_org_id = Column(Integer, ForeignKey("organizations.id"))
    access_rules = Column(JSON, default=dict)
    extra = Column(JSON, default=dict)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    channel = Column(String(50), default="in_app")
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    locale = Column(String(10), default="ms")
    title = Column(String(255))
    body = Column(Text)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey("events.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    rating = Column(Integer)
    comment = Column(Text)
    category = Column(String(50))
    status = Column(String(50), default="open")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
