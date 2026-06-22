import uuid
from datetime import date, datetime
from enum import Enum
from typing import Dict, List, Optional

from sqlalchemy import JSON, Column, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlmodel import Field, Relationship, SQLModel

SQLModel.model_config = {**SQLModel.model_config, "arbitrary_types_allowed": True}


class RoleEnum(str, Enum):
    STUDENT = "STUDENT"
    PROFESSOR = "PROFESSOR"
    ADMIN = "ADMIN"
    SUPER_ADMIN = "SUPER_ADMIN"


class AccountStatus(str, Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    PENDING_VERIFICATION = "PENDING_VERIFICATION"
    DEACTIVATED = "DEACTIVATED"


class OppTypeEnum(str, Enum):
    RESEARCH = "RESEARCH"
    SCHOLARSHIP = "SCHOLARSHIP"
    JOB = "JOB"


class OppStatusEnum(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    DRAFT = "DRAFT"


class AppStatusEnum(str, Enum):
    APPLIED = "APPLIED"
    SHORTLISTED = "SHORTLISTED"
    ASSESSMENT_PENDING = "ASSESSMENT_PENDING"
    INTERVIEW_SCHEDULED = "INTERVIEW_SCHEDULED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class AssessStatusEnum(str, Enum):
    DRAFT = "DRAFT"
    DEPLOYED = "DEPLOYED"
    IN_PROGRESS = "IN_PROGRESS"
    CLOSED = "CLOSED"


class SeverityEnum(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ChannelEnum(str, Enum):
    IN_APP = "IN_APP"
    EMAIL = "EMAIL"
    BOTH = "BOTH"


class DocTypeEnum(str, Enum):
    CV = "CV"
    TRANSCRIPT = "TRANSCRIPT"
    FACULTY_CREDENTIAL = "FACULTY_CREDENTIAL"
    OTHER = "OTHER"


class ReportTypeEnum(str, Enum):
    ZINDEX_TREND = "ZINDEX_TREND"
    OPPORTUNITY_FILL = "OPPORTUNITY_FILL"
    ASSESSMENT_PERFORMANCE = "ASSESSMENT_PERFORMANCE"
    APPLICATION_ANALYTICS = "APPLICATION_ANALYTICS"


class VerifStatusEnum(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    AWAITING_MORE_INFO = "AWAITING_MORE_INFO"


class QuestionTypeEnum(str, Enum):
    MCQ = "MCQ"
    CODING = "CODING"
    SHORT_ANSWER = "SHORT_ANSWER"


def create_uuid() -> str:
    return str(uuid.uuid4())


class UserBase(SQLModel):
    name: str
    email: str = Field(sa_column=Column(String, unique=True, index=True, nullable=False))
    role: RoleEnum = RoleEnum.STUDENT
    status: AccountStatus = AccountStatus.PENDING_VERIFICATION
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None


class User(UserBase, table=True):
    __tablename__ = "user"

    user_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    password_hash: str

    student: Student = Relationship(back_populates="user")
    professor: Professor = Relationship(back_populates="user")
    admin: Admin = Relationship(back_populates="user")


class Student(SQLModel, table=True):
    __tablename__ = "student"

    student_id: str = Field(foreign_key="user.user_id", primary_key=True, index=True)
    institution: Optional[str] = None
    degree_program: Optional[str] = None
    semester: Optional[int] = None
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)
    projects: Optional[str] = None
    publications: Optional[int] = Field(default=0, ge=0)
    skills: Optional[str] = None
    certifications: Optional[str] = None

    user: User = Relationship(back_populates="student")
    zindex_scores: Mapped[List[ZIndexScore]] = Relationship(back_populates="student")
    applications: Mapped[List[Application]] = Relationship(back_populates="student")


class Professor(SQLModel, table=True):
    __tablename__ = "professor"

    professor_id: str = Field(foreign_key="user.user_id", primary_key=True, index=True)
    institution: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    faculty_id: Optional[str] = None
    is_verified: bool = False

    user: User = Relationship(back_populates="professor")
    opportunities: Mapped[List[Opportunity]] = Relationship(back_populates="professor")


class Admin(SQLModel, table=True):
    __tablename__ = "admin"

    admin_id: str = Field(foreign_key="user.user_id", primary_key=True, index=True)
    admin_level: int = Field(default=1, ge=1)

    user: User = Relationship(back_populates="admin")


class SuperAdmin(SQLModel, table=True):
    __tablename__ = "super_admin"

    super_admin_id: str = Field(foreign_key="user.user_id", primary_key=True, index=True)


class ZIndexScore(SQLModel, table=True):
    __tablename__ = "zindex_score"

    score_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    student_id: str = Field(foreign_key="student.student_id", nullable=False)
    composite_score: float = Field(ge=0.0, le=100.0)
    gpa_weight: float = Field(default=0.0)
    project_score: float = Field(default=0.0)
    publication_score: float = Field(default=0.0)
    assessment_score: float = Field(default=0.0)
    extracurricular_score: float = Field(default=0.0)
    computed_at: datetime = Field(default_factory=datetime.utcnow)
    nl_explanation: Optional[str] = None

    student: "Student" = Relationship()


class WeightConfig(SQLModel, table=True):
    __tablename__ = "weight_config"

    config_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    opportunity_id: Optional[str] = Field(foreign_key="opportunity.opportunity_id", default=None, index=True)
    gpa_w: float = Field(default=0.0)
    project_w: float = Field(default=0.0)
    publication_w: float = Field(default=0.0)
    assessment_w: float = Field(default=0.0)
    extracurricular_w: float = Field(default=0.0)
    created_by: str = Field(foreign_key="user.user_id", nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    opportunity: Opportunity = Relationship()
    creator: User = Relationship()


class ScoreHistory(SQLModel, table=True):
    __tablename__ = "score_history"

    history_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    student_id: str = Field(foreign_key="student.student_id", nullable=False, index=True)
    score_snapshot: float = Field(ge=0.0, le=100.0)
    recorded_at: datetime = Field(default_factory=datetime.utcnow)
    dimension_breakdown: Dict[str, float] = Field(sa_column=Column(JSON), default_factory=dict)

    student: Student = Relationship()


class Opportunity(SQLModel, table=True):
    __tablename__ = "opportunity"

    opportunity_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    professor_id: str = Field(foreign_key="professor.professor_id", nullable=False, index=True)
    title: str
    type: OppTypeEnum
    domain: str
    description: str
    required_qualifications: Optional[str] = None
    min_zindex_threshold: float = Field(default=0.0, ge=0.0, le=100.0)
    num_openings: int = Field(default=1, ge=1)
    deadline: date
    status: OppStatusEnum = Field(default=OppStatusEnum.DRAFT)
    published_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    professor: Professor = Relationship(back_populates="opportunities")
    applications: Mapped[List[Application]] = Relationship(back_populates="opportunity")


class Application(SQLModel, table=True):
    __tablename__ = "application"
    __table_args__ = (UniqueConstraint("student_id", "opportunity_id", name="uq_application_student_opportunity"),)

    application_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    student_id: str = Field(foreign_key="student.student_id", nullable=False, index=True)
    opportunity_id: str = Field(foreign_key="opportunity.opportunity_id", nullable=False, index=True)
    motivation_statement: Optional[str] = None
    status: AppStatusEnum = Field(default=AppStatusEnum.APPLIED)
    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    student: Student = Relationship(back_populates="applications")
    opportunity: Opportunity = Relationship(back_populates="applications")


class Assessment(SQLModel, table=True):
    __tablename__ = "assessment"

    assessment_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    professor_id: str = Field(foreign_key="professor.professor_id", nullable=False, index=True)
    opportunity_id: str = Field(foreign_key="opportunity.opportunity_id", nullable=False, index=True)
    title: str
    window_start: datetime
    window_end: datetime
    proctored: bool = False
    randomise_order: bool = False
    status: AssessStatusEnum = Field(default=AssessStatusEnum.DRAFT)
    tab_switch_limit: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    professor: Professor = Relationship()
    opportunity: Opportunity = Relationship()
    questions: List[Question] = Relationship()
    submissions: List[Submission] = Relationship()


class Question(SQLModel, table=True):
    __tablename__ = "question"

    question_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    assessment_id: str = Field(foreign_key="assessment.assessment_id", nullable=False, index=True)
    text: str
    marks: int = Field(default=0, ge=0)
    order: int = Field(default=0, ge=0)
    question_type: QuestionTypeEnum = Field(sa_column=Column("type", String, nullable=False))

    # Question-type specific fields
    options: Optional[List[str]] = Field(sa_column=Column(JSON), default_factory=list)
    correct_index: Optional[int] = None
    language: Optional[str] = None
    test_cases: Optional[List[Dict[str, str]]] = Field(sa_column=Column(JSON), default_factory=list)
    solution_template: Optional[str] = None
    sample_answer: Optional[str] = None
    max_words: Optional[int] = Field(default=None, ge=0)

    assessment: Optional[Assessment] = Relationship()


class Submission(SQLModel, table=True):
    __tablename__ = "submission"

    submission_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    student_id: str = Field(foreign_key="student.student_id", nullable=False, index=True)
    assessment_id: str = Field(foreign_key="assessment.assessment_id", nullable=False, index=True)
    responses: Dict[str, str] = Field(sa_column=Column(JSON), default_factory=dict)
    score: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    submitted_at: Optional[datetime] = None
    auto_saved_at: Optional[datetime] = None
    proctoring_flags: int = Field(default=0, ge=0)

    student: Student = Relationship()
    assessment: Assessment = Relationship()
    proctoring_logs: List[ProctoringLog] = Relationship()


class ProctoringLog(SQLModel, table=True):
    __tablename__ = "proctoring_log"

    log_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    submission_id: str = Field(foreign_key="submission.submission_id", nullable=False)
    event_type: str
    severity: SeverityEnum
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    evidence: Optional[str] = None

    submission: Submission = Relationship()


class Notification(SQLModel, table=True):
    __tablename__ = "notification"

    notif_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    recipient_id: str = Field(foreign_key="user.user_id", nullable=False)
    channel: ChannelEnum
    subject: str
    body: str
    sent_at: datetime = Field(default_factory=datetime.utcnow)
    is_read: bool = False

    recipient: User = Relationship()


class Report(SQLModel, table=True):
    __tablename__ = "report"

    report_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    generated_by: str = Field(foreign_key="user.user_id", nullable=False, index=True)
    type: ReportTypeEnum
    date_range_start: datetime
    date_range_end: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    data: Dict[str, object] = Field(sa_column=Column(JSON), default_factory=dict)

    generated_by_user: User = Relationship()


class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_log"

    log_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    actor_id: str = Field(foreign_key="user.user_id", nullable=False)
    actor_role: RoleEnum
    action: str
    target_entity_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None

    actor: User = Relationship()


class Verification(SQLModel, table=True):
    __tablename__ = "verification"

    verification_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    professor_id: str = Field(foreign_key="professor.professor_id", nullable=False)
    admin_id: Optional[str] = Field(foreign_key="admin.admin_id", default=None)
    status: VerifStatusEnum = Field(default=VerifStatusEnum.PENDING)
    decision: Optional[str] = None
    reason: Optional[str] = None
    decided_at: Optional[datetime] = None

    professor: Professor = Relationship()
    admin: Admin = Relationship()


class Document(SQLModel, table=True):
    __tablename__ = "document"

    document_id: str = Field(default_factory=create_uuid, primary_key=True, index=True)
    owner_id: str = Field(foreign_key="user.user_id", nullable=False)
    application_id: Optional[str] = Field(foreign_key="application.application_id", default=None)
    type: DocTypeEnum
    file_path: str
    file_size: int = Field(ge=0, le=5242880)
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

    owner: Optional[User] = Relationship()
    application: Optional[Application] = Relationship()
