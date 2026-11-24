import uuid
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.portfolio import Inquiry
from app.schemas.contact import (
    InquiryResponseSchema,
    InquiryListResponseSchema,
    InquiryStatsResponseSchema,
)

router = APIRouter()


@router.get("/stats", response_model=InquiryStatsResponseSchema)
def get_inquiry_stats(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    """Returns overall inquiry metrics for the admin dashboard."""
    total = db.query(Inquiry).count()
    unread = db.query(Inquiry).filter(Inquiry.is_read.is_(False)).count()
    read = db.query(Inquiry).filter(Inquiry.is_read.is_(True)).count()

    return InquiryStatsResponseSchema(
        total=total,
        unread=unread,
        read=read,
        failed_email=0,
    )


@router.get("", response_model=InquiryListResponseSchema)
def list_inquiries(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[str] = Query(default="all", alias="status"),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    """
    Returns paginated inquiries with optional status filtering and search.
    """
    query = db.query(Inquiry)

    # Status filtering
    if status_filter == "unread":
        query = query.filter(Inquiry.is_read.is_(False))
    elif status_filter == "read":
        query = query.filter(Inquiry.is_read.is_(True))
    elif status_filter == "failed":
        query = query.filter(Inquiry.email_status == "FAILED")

    # Search filtering
    if search:
        search_term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Inquiry.name.ilike(search_term),
                Inquiry.email.ilike(search_term),
                Inquiry.subject.ilike(search_term),
            )
        )

    total = query.count()
    unread_count = db.query(Inquiry).filter(Inquiry.is_read.is_(False)).count()

    items = (
        query.order_by(Inquiry.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return InquiryListResponseSchema(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        unread_count=unread_count,
    )


@router.get("/{inquiry_id}", response_model=InquiryResponseSchema)
def get_inquiry(
    inquiry_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    """Retrieve full details of an inquiry."""
    inquiry = db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
    if not inquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inquiry not found.",
        )
    return inquiry


@router.patch("/{inquiry_id}/read", response_model=InquiryResponseSchema)
def mark_inquiry_as_read(
    inquiry_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    """Mark an inquiry as read."""
    inquiry = db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
    if not inquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inquiry not found.",
        )
    inquiry.is_read = True
    db.commit()
    db.refresh(inquiry)
    return inquiry


@router.patch("/{inquiry_id}/unread", response_model=InquiryResponseSchema)
def mark_inquiry_as_unread(
    inquiry_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    """Mark an inquiry as unread."""
    inquiry = db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
    if not inquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inquiry not found.",
        )
    inquiry.is_read = False
    db.commit()
    db.refresh(inquiry)
    return inquiry


@router.delete("/{inquiry_id}", status_code=status.HTTP_200_OK)
def delete_inquiry(
    inquiry_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    """Permanently delete an inquiry record."""
    inquiry = db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
    if not inquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inquiry not found.",
        )
    db.delete(inquiry)
    db.commit()
    return {"message": "Inquiry successfully deleted."}
