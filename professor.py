from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.dependencies import get_current_user, require_role
from app.db import engine
from app.models import Application, AppStatusEnum, Opportunity, OppStatusEnum, Professor, User
from app.schemas import OpportunityCreate, OpportunityRead, OpportunityUpdate

router = APIRouter()


@router.post("/opportunities", response_model=OpportunityRead, status_code=status.HTTP_201_CREATED)
def create_opportunity(
    opp_data: OpportunityCreate,
    current_user: User = Depends(require_role("PROFESSOR"))
) -> Opportunity:
    """Create a new opportunity. Only accessible by professors."""
    with Session(engine) as session:
        # Verify professor exists
        professor = session.exec(
            select(Professor).where(Professor.professor_id == current_user.user_id)
        ).first()
        if not professor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Professor profile not found"
            )

        opportunity = Opportunity(
            professor_id=current_user.user_id,
            title=opp_data.title,
            type=opp_data.type,
            domain=opp_data.domain,
            description=opp_data.description,
            required_qualifications=opp_data.required_qualifications,
            min_zindex_threshold=opp_data.min_zindex_threshold,
            num_openings=opp_data.num_openings,
            deadline=opp_data.deadline,
            status=OppStatusEnum.DRAFT
        )
        session.add(opportunity)
        session.commit()
        session.refresh(opportunity)
        return opportunity


@router.get("/opportunities", response_model=List[OpportunityRead])
def get_my_opportunities(
    current_user: User = Depends(require_role("PROFESSOR")),
    status_filter: str = None
) -> List[Opportunity]:
    """Get all opportunities created by the current professor."""
    with Session(engine) as session:
        query = select(Opportunity).where(Opportunity.professor_id == current_user.user_id)
        
        if status_filter:
            try:
                status_enum = OppStatusEnum[status_filter.upper()]
                query = query.where(Opportunity.status == status_enum)
            except KeyError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid status. Valid options: {', '.join([s.value for s in OppStatusEnum])}"
                )
        
        opportunities = session.exec(query).all()
        return opportunities


@router.get("/opportunities/{opportunity_id}", response_model=OpportunityRead)
def get_opportunity(
    opportunity_id: str,
    current_user: User = Depends(require_role("PROFESSOR"))
) -> Opportunity:
    """Get a specific opportunity. Must be created by current professor."""
    with Session(engine) as session:
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.professor_id == current_user.user_id
            )
        ).first()
        if not opportunity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opportunity not found or you don't have permission to access it"
            )
        return opportunity


@router.put("/opportunities/{opportunity_id}", response_model=OpportunityRead)
def update_opportunity(
    opportunity_id: str,
    opp_update: OpportunityUpdate,
    current_user: User = Depends(require_role("PROFESSOR"))
) -> Opportunity:
    """Update an opportunity. Only DRAFT opportunities can be fully updated."""
    with Session(engine) as session:
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.professor_id == current_user.user_id
            )
        ).first()
        if not opportunity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opportunity not found or you don't have permission to modify it"
            )

        # Only allow updates to DRAFT opportunities
        if opportunity.status != OppStatusEnum.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only DRAFT opportunities can be edited"
            )

        # Update fields if provided
        update_data = opp_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(opportunity, key, value)

        session.add(opportunity)
        session.commit()
        session.refresh(opportunity)
        return opportunity


@router.post("/opportunities/{opportunity_id}/publish", response_model=OpportunityRead)
def publish_opportunity(
    opportunity_id: str,
    current_user: User = Depends(require_role("PROFESSOR"))
) -> Opportunity:
    """Publish a DRAFT opportunity to make it visible to students."""
    with Session(engine) as session:
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.professor_id == current_user.user_id
            )
        ).first()
        if not opportunity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opportunity not found or you don't have permission to modify it"
            )

        if opportunity.status != OppStatusEnum.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only DRAFT opportunities can be published"
            )

        opportunity.status = OppStatusEnum.OPEN
        opportunity.published_at = datetime.utcnow()
        session.add(opportunity)
        session.commit()
        session.refresh(opportunity)
        return opportunity


@router.post("/opportunities/{opportunity_id}/close", response_model=OpportunityRead)
def close_opportunity(
    opportunity_id: str,
    current_user: User = Depends(require_role("PROFESSOR"))
) -> Opportunity:
    """Close an OPEN opportunity to prevent further applications."""
    with Session(engine) as session:
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.professor_id == current_user.user_id
            )
        ).first()
        if not opportunity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opportunity not found or you don't have permission to modify it"
            )

        if opportunity.status != OppStatusEnum.OPEN:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only OPEN opportunities can be closed"
            )

        opportunity.status = OppStatusEnum.CLOSED
        session.add(opportunity)
        session.commit()
        session.refresh(opportunity)
        return opportunity


@router.delete("/opportunities/{opportunity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_opportunity(
    opportunity_id: str,
    current_user: User = Depends(require_role("PROFESSOR"))
) -> None:
    """Delete a DRAFT opportunity."""
    with Session(engine) as session:
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.professor_id == current_user.user_id
            )
        ).first()
        if not opportunity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Opportunity not found or you don't have permission to delete it"
            )

        if opportunity.status != OppStatusEnum.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only DRAFT opportunities can be deleted"
            )

        session.delete(opportunity)
        session.commit()


@router.put("/opportunities/{opportunity_id}/applications/{application_id}")
def update_application_status(
    opportunity_id: str,
    application_id: str,
    body: dict,
    current_user: User = Depends(require_role("PROFESSOR"))
):
    """Update the status of an application (SHORTLISTED, REJECTED, ACCEPTED)."""
    from app.models import Application, AppStatusEnum

    allowed_statuses = {AppStatusEnum.SHORTLISTED, AppStatusEnum.REJECTED, AppStatusEnum.ACCEPTED}

    new_status_raw = body.get("status")
    if not new_status_raw:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing 'status' field")

    try:
        new_status = AppStatusEnum(new_status_raw.upper())
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed: {', '.join(s.value for s in allowed_statuses)}"
        )

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed: {', '.join(s.value for s in allowed_statuses)}"
        )

    with Session(engine) as session:
        # Verify opportunity belongs to this professor
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.professor_id == current_user.user_id
            )
        ).first()
        if not opportunity:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found or access denied")

        # Verify application belongs to this opportunity
        application = session.exec(
            select(Application).where(
                Application.application_id == application_id,
                Application.opportunity_id == opportunity_id
            )
        ).first()
        if not application:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        application.status = new_status
        application.updated_at = datetime.utcnow()
        session.add(application)
        session.commit()
        session.refresh(application)

        return {
            "application_id": application.application_id,
            "student_id": application.student_id,
            "opportunity_id": application.opportunity_id,
            "status": application.status,
            "updated_at": application.updated_at,
        }


@router.get("/opportunities/{opportunity_id}/applications")
def list_applications_for_opportunity(
    opportunity_id: str,
    current_user: User = Depends(require_role("PROFESSOR"))
):
    """List applications for an opportunity owned by the current professor."""
    from app.models import Application, Student

    with Session(engine) as session:
        # Verify that the opportunity belongs to current professor
        opportunity = session.exec(
            select(Opportunity).where(
                Opportunity.opportunity_id == opportunity_id,
                Opportunity.professor_id == current_user.user_id
            )
        ).first()
        if not opportunity:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found or you don't have permission")

        apps = session.exec(select(Application).where(Application.opportunity_id == opportunity_id)).all()
        results = []
        for a in apps:
            student = session.exec(select(Student).where(Student.student_id == a.student_id)).first()
            applicant_user = None
            if student:
                applicant_user = session.get(User, student.student_id)
            results.append({
                "application_id": a.application_id,
                "student_id": a.student_id,
                "opportunity_id": a.opportunity_id,
                "motivation_statement": a.motivation_statement,
                "status": a.status,
                "submitted_at": a.submitted_at,
                "updated_at": a.updated_at,
                "applicant": {
                    "user_id": applicant_user.user_id if applicant_user else None,
                    "name": applicant_user.name if applicant_user else None,
                    "email": applicant_user.email if applicant_user else None,
                    "role": applicant_user.role if applicant_user else None,
                },
            })
        return results
