from datetime import date, datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, constr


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


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: constr(min_length=8)


class StudentCreate(UserCreate):
    institution: Optional[str] = None
    degree_program: Optional[str] = None
    semester: Optional[int] = None


class ProfessorCreate(UserCreate):
    institution: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    faculty_id: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[str] = None
    role: Optional[RoleEnum] = None


class UserRead(BaseModel):
    user_id: str
    name: str
    email: EmailStr
    role: RoleEnum
    status: AccountStatus
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        orm_mode = True


class OpportunityCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    type: OppTypeEnum
    domain: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10)
    required_qualifications: Optional[str] = None
    min_zindex_threshold: float = Field(default=0.0, ge=0.0, le=100.0)
    num_openings: int = Field(default=1, ge=1)
    deadline: date


class OpportunityUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    type: Optional[OppTypeEnum] = None
    domain: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    required_qualifications: Optional[str] = None
    min_zindex_threshold: Optional[float] = Field(None, ge=0.0, le=100.0)
    num_openings: Optional[int] = Field(None, ge=1)
    deadline: Optional[date] = None


class OpportunityRead(BaseModel):
    opportunity_id: str
    professor_id: str
    title: str
    type: OppTypeEnum
    domain: str
    description: str
    required_qualifications: Optional[str]
    min_zindex_threshold: float
    num_openings: int
    deadline: date
    status: OppStatusEnum
    published_at: Optional[datetime]
    created_at: datetime

    class Config:
        orm_mode = True


class AppStatusEnum(str, Enum):
    APPLIED = "APPLIED"
    SHORTLISTED = "SHORTLISTED"
    ASSESSMENT_PENDING = "ASSESSMENT_PENDING"
    INTERVIEW_SCHEDULED = "INTERVIEW_SCHEDULED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class ApplicationCreate(BaseModel):
    motivation_statement: Optional[str] = None


class ApplicantInfo(BaseModel):
    user_id: Optional[str]
    name: Optional[str]
    email: Optional[EmailStr]
    role: Optional[RoleEnum]


class ApplicationRead(BaseModel):
    application_id: str
    student_id: str
    opportunity_id: str
    motivation_statement: Optional[str]
    status: Optional[AppStatusEnum]
    submitted_at: datetime
    updated_at: datetime
    applicant: Optional[ApplicantInfo]

    class Config:
        orm_mode = True
