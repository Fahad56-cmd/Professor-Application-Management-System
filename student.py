from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.dependencies import get_current_user, require_role
from app.db import engine
from app.models import Opportunity, OppStatusEnum, User
from app.schemas import ApplicationCreate, UserRead, OpportunityRead

router = APIRouter()


@router.get("/profile", response_model=UserRead)
def get_profile(current_user: User = Depends(require_role("STUDENT"))) -> User:
    return current_user


@router.put("/profile", response_model=UserRead)
def update_profile(name: str, current_user: User = Depends(require_role("STUDENT"))) -> User:
    with Session(engine) as session:
        user = session.get(User, current_user.user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        user.name = name
        user.last_login = datetime.utcnow()
        session.add(user)
        session.commit()
        session.refresh(user)
        return user


@router.get("/my-applications")
def get_my_applications(
    current_user: User = Depends(require_role("STUDENT"))
):
    """Get all applications submitted by the current student."""
    from app.models import Application

    with Session(engine) as session:
        apps = session.exec(
            select(Application).where(Application.student_id == current_user.user_id)
        ).all()
        results = []
        for a in apps:
            opp = session.get(Opportunity, a.opportunity_id)
            results.append({
                "application_id": a.application_id,
                "opportunity_id": a.opportunity_id,
                "opportunity_title": opp.title if opp else "Unknown",
                "opportunity_type": opp.type if opp else None,
                "opportunity_domain": opp.domain if opp else None,
                "motivation_statement": a.motivation_statement,
                "status": a.status,
                "submitted_at": a.submitted_at,
                "updated_at": a.updated_at,
            })
        return results



def get_open_opportunities(
    current_user: User = Depends(require_role("STUDENT")),
    opp_type: str = None,
    domain: str = None
) -> List[Opportunity]:
    """
    Get all OPEN opportunities available for students to apply to.
    Can be filtered by opportunity type or domain.
    """
    with Session(engine) as session:
        query = select(Opportunity).where(Opportunity.status == OppStatusEnum.OPEN)
        
        if opp_type:
            try:
                from app.models import OppTypeEnum
                opp_type_enum = OppTypeEnum[opp_type.upper()]
                query = query.where(Opportunity.type == opp_type_enum)
            except KeyError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid opportunity type. Valid options: RESEARCH, SCHOLARSHIP, JOB"
                )
        
        if domain:
            query = query.where(Opportunity.domain.ilike(f"%{domain}%"))
        
        opportunities = session.exec(query).all()
        return opportunities


@router.get("/opportunities/{opportunity_id}", response_model=OpportunityRead)
def get_opportunity_detail(
    opportunity_id: str,
    current_user: User = Depends(require_role("STUDENT"))
) -> Opportunity:
    """Get detailed information about a specific OPEN opportunity."""
    with Session(engine) as session:
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.status == OppStatusEnum.OPEN
            )
        ).first()
        if not opportunity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opportunity not found or is not currently available"
            )
        return opportunity


@router.post("/opportunities/{opportunity_id}/apply", status_code=status.HTTP_201_CREATED)
def apply_to_opportunity(
    opportunity_id: str,
    body: ApplicationCreate,
    current_user: User = Depends(require_role("STUDENT"))
):
    """Apply to an OPEN opportunity as the current student. Prevent duplicate applications."""
    from app.models import Application, Student

    with Session(engine) as session:
        # ensure student profile exists
        student = session.exec(select(Student).where(Student.student_id == current_user.user_id)).first()
        if not student:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found")

        # ensure opportunity exists and is open
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.status == OppStatusEnum.OPEN
            )
        ).first()
        if not opportunity:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found or not open")

        # prevent duplicate
        existing = session.exec(select(Application).where(Application.student_id == student.student_id, Application.opportunity_id == opportunity_id)).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You have already applied to this opportunity")

        application = Application(
            student_id=student.student_id,
            opportunity_id=opportunity_id,
            motivation_statement=body.motivation_statement or None,
        )
        session.add(application)
        session.commit()
        session.refresh(application)
        return application

