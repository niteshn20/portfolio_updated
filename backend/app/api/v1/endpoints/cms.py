import logging
import uuid
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy import func, text
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_admin
from app.models.portfolio import (
    Project,
    Profile,
    Experience,
    Education,
    SkillCategory,
    Skill,
    Certification,
    SocialLink,
    SiteSettings,
)
from app.models.cms_meta import ContentVersion, AuditLog, DeploymentJob
from app.schemas.cms import (
    ProjectCreateSchema,
    ProjectUpdateSchema,
    ProjectResponseSchema,
    ReorderRequest,
    ProfileUpdateSchema,
    ProfileResponseSchema,
    SkillCreateSchema,
    SkillUpdateSchema,
    SkillResponseSchema,
    CategoryCreateSchema,
    CategoryWithSkillsResponseSchema,
    ExperienceCreateSchema,
    ExperienceUpdateSchema,
    ExperienceResponseSchema,
    EducationCreateSchema,
    EducationUpdateSchema,
    EducationResponseSchema,
    CertificationCreateSchema,
    CertificationUpdateSchema,
    CertificationResponseSchema,
    SocialLinkCreateSchema,
    SocialLinkUpdateSchema,
    SocialLinkResponseSchema,
    SiteSettingsUpdateSchema,
    SiteSettingsResponseSchema,
    DeploymentJobResponseSchema,
    AuditLogResponseSchema,
    OverviewStatsResponseSchema,
    MediaUploadResponseSchema,
)
from sqlalchemy import text
from app.services.audit import log_action
from app.services.snapshot import generate_and_commit_snapshot
from app.services.deploy import enqueue_deployment_job, execute_deployment_job
from app.services.storage import storage_service, ALLOWED_FOLDERS

router = APIRouter()
cms_logger = logging.getLogger("app.error")

SNAPSHOT_ADVISORY_LOCK_ID = 847291039


def _commit_and_publish(db: Session, admin_username: str, trigger_source: str = "admin_save", force: bool = False):
    """
    Two-phase reliable publishing workflow:
    Phase 1: Commit CMS content updates to PostgreSQL (ensuring edits are never lost).
    Phase 2: Under PostgreSQL transaction advisory lock (847291039):
             - Generate atomic snapshot from PostgreSQL
             - Verify schema integrity
             - Detect hash idempotency
             - Atomically update local snapshot
             - Create ContentVersion & DeploymentJob
             - Execute deployment trigger
             - If snapshot/deploy fails, record recoverable FAILED DeploymentJob.
    """
    # 1. Commit primary CMS data changes so PostgreSQL remains the single source of truth
    db.commit()

    # 2. Acquire transaction-scoped distributed advisory lock in the publishing transaction
    try:
        if db.bind and db.bind.dialect.name == "postgresql":
            db.execute(text(f"SELECT pg_advisory_xact_lock({SNAPSHOT_ADVISORY_LOCK_ID})"))

        version, snapshot_hash, is_new_version = generate_and_commit_snapshot(
            db, admin_username, force=force
        )

        # Check if we should trigger deployment
        latest_job = (
            db.query(DeploymentJob)
            .order_by(DeploymentJob.created_at.desc())
            .first()
        )
        should_deploy = is_new_version or force or (latest_job and latest_job.status in ("FAILED", "STALE"))

        if should_deploy:
            job = enqueue_deployment_job(db, version, trigger_source=trigger_source)
            execute_deployment_job(db, job)

        db.commit()
    except Exception as exc:
        db.rollback()
        # In a separate transaction, record a recoverable FAILED deployment job
        try:
            latest_ver = db.query(ContentVersion).order_by(ContentVersion.version.desc()).first()
            fallback_ver = latest_ver.version if latest_ver else 0
            failed_job = DeploymentJob(
                content_version=fallback_ver,
                status="FAILED",
                trigger_source=trigger_source,
                error_message=f"Publishing failed: {str(exc)[:500]}",
                started_at=datetime.now(timezone.utc),
                completed_at=datetime.now(timezone.utc),
            )
            db.add(failed_job)
            db.commit()
        except Exception:
            db.rollback()
        raise


# ==========================================
# 1. OVERVIEW & TELEMETRY
# ==========================================
@router.get("/overview", response_model=OverviewStatsResponseSchema)
def get_cms_overview(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    total_projects = db.query(Project).count()
    published_projects = db.query(Project).filter(Project.is_published == True).count()
    draft_projects = total_projects - published_projects
    total_skills = db.query(Skill).count()
    total_experiences = db.query(Experience).count()
    total_certifications = db.query(Certification).count()

    latest_ver = db.query(ContentVersion).order_by(ContentVersion.version.desc()).first()
    latest_update = latest_ver.generated_at if latest_ver else None

    latest_logs = (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(6)
        .all()
    )

    latest_job = (
        db.query(DeploymentJob)
        .order_by(DeploymentJob.created_at.desc())
        .first()
    )

    return OverviewStatsResponseSchema(
        total_projects=total_projects,
        published_projects=published_projects,
        draft_projects=draft_projects,
        total_skills=total_skills,
        total_experiences=total_experiences,
        total_certifications=total_certifications,
        last_content_version=latest_ver.version if latest_ver else 0,
        latest_update=latest_update,
        latest_audit_logs=latest_logs,
        latest_deployment=latest_job,
    )


# ==========================================
# 2. PROJECTS CRUD
# ==========================================
FEATURED_PROJECTS_LOCK_ID = 847291038
MAX_FEATURED_PROJECTS = 5


def _validate_featured_limit(db: Session, target_project_id: Optional[str] = None):
    """
    Transaction-level advisory lock serializes concurrent featured updates.
    Automatically released upon commit or rollback.
    """
    db.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": FEATURED_PROJECTS_LOCK_ID})
    
    query = db.query(func.count(Project.id)).filter(Project.is_featured.is_(True))
    if target_project_id:
        query = query.filter(Project.id != target_project_id)
    
    featured_count = query.scalar() or 0
    if featured_count >= MAX_FEATURED_PROJECTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum of {MAX_FEATURED_PROJECTS} featured projects allowed. Currently {featured_count}/{MAX_FEATURED_PROJECTS} slots are occupied. Please unfeature an existing project before featuring this one.",
        )


@router.get("/projects", response_model=List[ProjectResponseSchema])
def list_projects(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    query = db.query(Project)
    if category and category != "All":
        query = query.filter(Project.category == category)
    return query.order_by(Project.display_order.asc()).all()


@router.post("/projects", response_model=ProjectResponseSchema, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    existing = db.query(Project).filter(Project.id == payload.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Project with slug '{payload.id}' already exists.",
        )

    if payload.is_featured:
        _validate_featured_limit(db)

    project = Project(**payload.model_dump())
    db.add(project)
    log_action(db, admin["username"], "project", project.id, "CREATE", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return project


@router.get("/projects/{project_id}", response_model=ProjectResponseSchema)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.put("/projects/{project_id}", response_model=ProjectResponseSchema)
def update_project(
    project_id: str,
    payload: ProjectUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    update_data = payload.model_dump(exclude_unset=True)

    # Only validate limit if changing from unfeatured to featured
    if update_data.get("is_featured") is True and not project.is_featured:
        _validate_featured_limit(db, target_project_id=project_id)

    for key, val in update_data.items():
        setattr(project, key, val)

    log_action(db, admin["username"], "project", project.id, "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return project


@router.delete("/projects/{project_id}", status_code=status.HTTP_200_OK)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    db.delete(project)
    log_action(db, admin["username"], "project", project_id, "DELETE", {"title": project.title})
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": f"Project '{project_id}' deleted successfully."}


@router.post("/projects/reorder", status_code=status.HTTP_200_OK)
def reorder_projects(
    payload: ReorderRequest,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    for item in payload.orders:
        db.query(Project).filter(Project.id == item.id).update(
            {"display_order": item.display_order}
        )

    log_action(db, admin["username"], "project", "batch", "REORDER", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Projects reordered successfully."}


# ==========================================
# 3. PROFILE MANAGEMENT
# ==========================================
@router.get("/profile", response_model=ProfileResponseSchema)
def get_profile(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    profile = db.query(Profile).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return profile


@router.put("/profile", response_model=ProfileResponseSchema)
def update_profile(
    payload: ProfileUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    profile = db.query(Profile).first()
    if not profile:
        profile = Profile(name="Admin", role="Engineer", image_url="", alt_text="", headline="")
        db.add(profile)

    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(profile, key, val)

    log_action(db, admin["username"], "profile", str(profile.id), "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return profile


# ==========================================
# 4. SKILLS & CATEGORIES
# ==========================================
@router.get("/skills", response_model=List[CategoryWithSkillsResponseSchema])
def list_skills(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    return (
        db.query(SkillCategory)
        .order_by(SkillCategory.display_order.asc())
        .all()
    )


@router.post("/categories", response_model=CategoryWithSkillsResponseSchema, status_code=status.HTTP_201_CREATED)
def create_skill_category(
    payload: CategoryCreateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    existing = db.query(SkillCategory).filter(SkillCategory.id == payload.id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category slug already exists.")

    category = SkillCategory(**payload.model_dump())
    db.add(category)
    log_action(db, admin["username"], "skill_category", category.id, "CREATE", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return category


@router.post("/skills", response_model=SkillResponseSchema, status_code=status.HTTP_201_CREATED)
def create_skill(
    payload: SkillCreateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    cat = db.query(SkillCategory).filter(SkillCategory.id == payload.category_id).first()
    if not cat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill category not found")

    skill = Skill(**payload.model_dump())
    db.add(skill)
    log_action(db, admin["username"], "skill", str(skill.id), "CREATE", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return skill


@router.put("/skills/{skill_id}", response_model=SkillResponseSchema)
def update_skill(
    skill_id: uuid.UUID,
    payload: SkillUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(skill, key, val)

    log_action(db, admin["username"], "skill", str(skill.id), "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return skill


@router.delete("/skills/{skill_id}", status_code=status.HTTP_200_OK)
def delete_skill(
    skill_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")

    db.delete(skill)
    log_action(db, admin["username"], "skill", str(skill_id), "DELETE", {"name": skill.name})
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": f"Skill '{skill.name}' deleted successfully."}


# ==========================================
# 5. EXPERIENCE CRUD
# ==========================================
@router.get("/experiences", response_model=List[ExperienceResponseSchema])
def list_experiences(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    return db.query(Experience).order_by(Experience.display_order.asc()).all()


@router.post("/experiences", response_model=ExperienceResponseSchema, status_code=status.HTTP_201_CREATED)
def create_experience(
    payload: ExperienceCreateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    existing = db.query(Experience).filter(Experience.id == payload.id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Experience ID already exists.")

    exp = Experience(**payload.model_dump())
    db.add(exp)
    log_action(db, admin["username"], "experience", exp.id, "CREATE", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return exp


@router.put("/experiences/{exp_id}", response_model=ExperienceResponseSchema)
def update_experience(
    exp_id: str,
    payload: ExperienceUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    exp = db.query(Experience).filter(Experience.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experience not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(exp, key, val)

    log_action(db, admin["username"], "experience", exp.id, "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return exp


@router.delete("/experiences/{exp_id}", status_code=status.HTTP_200_OK)
def delete_experience(
    exp_id: str,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    exp = db.query(Experience).filter(Experience.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experience not found")

    db.delete(exp)
    log_action(db, admin["username"], "experience", exp_id, "DELETE", {"role": exp.role})
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Experience deleted successfully."}


@router.post("/experiences/reorder", status_code=status.HTTP_200_OK)
def reorder_experiences(
    payload: ReorderRequest,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    for item in payload.orders:
        db.query(Experience).filter(Experience.id == item.id).update({"display_order": item.display_order})
    log_action(db, admin["username"], "experience", "batch", "REORDER", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Experiences reordered successfully."}


# ==========================================
# 6. EDUCATION CRUD
# ==========================================
@router.get("/educations", response_model=List[EducationResponseSchema])
def list_educations(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    return db.query(Education).order_by(Education.display_order.asc()).all()


@router.post("/educations", response_model=EducationResponseSchema, status_code=status.HTTP_201_CREATED)
def create_education(
    payload: EducationCreateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    edu = Education(**payload.model_dump())
    db.add(edu)
    log_action(db, admin["username"], "education", str(edu.id), "CREATE", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return edu


@router.put("/educations/{edu_id}", response_model=EducationResponseSchema)
def update_education(
    edu_id: uuid.UUID,
    payload: EducationUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    edu = db.query(Education).filter(Education.id == edu_id).first()
    if not edu:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Education record not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(edu, key, val)

    log_action(db, admin["username"], "education", str(edu.id), "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return edu


@router.delete("/educations/{edu_id}", status_code=status.HTTP_200_OK)
def delete_education(
    edu_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    edu = db.query(Education).filter(Education.id == edu_id).first()
    if not edu:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Education record not found")

    db.delete(edu)
    log_action(db, admin["username"], "education", str(edu_id), "DELETE", {"degree": edu.degree})
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Education record deleted successfully."}


# ==========================================
# 7. CERTIFICATIONS CRUD
# ==========================================
@router.get("/certifications", response_model=List[CertificationResponseSchema])
def list_certifications(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    return db.query(Certification).order_by(Certification.display_order.asc()).all()


@router.post("/certifications", response_model=CertificationResponseSchema, status_code=status.HTTP_201_CREATED)
def create_certification(
    payload: CertificationCreateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    existing = db.query(Certification).filter(Certification.id == payload.id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Certification ID already exists.")

    cert = Certification(**payload.model_dump())
    db.add(cert)
    log_action(db, admin["username"], "certification", cert.id, "CREATE", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return cert


@router.put("/certifications/{cert_id}", response_model=CertificationResponseSchema)
def update_certification(
    cert_id: str,
    payload: CertificationUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    cert = db.query(Certification).filter(Certification.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certification not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(cert, key, val)

    log_action(db, admin["username"], "certification", cert.id, "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return cert


@router.delete("/certifications/{cert_id}", status_code=status.HTTP_200_OK)
def delete_certification(
    cert_id: str,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    cert = db.query(Certification).filter(Certification.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Certification not found")

    db.delete(cert)
    log_action(db, admin["username"], "certification", cert_id, "DELETE", {"title": cert.title})
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Certification deleted successfully."}


@router.post("/certifications/reorder", status_code=status.HTTP_200_OK)
def reorder_certifications(
    payload: ReorderRequest,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    for item in payload.orders:
        db.query(Certification).filter(Certification.id == item.id).update({"display_order": item.display_order})
    log_action(db, admin["username"], "certification", "batch", "REORDER", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Certifications reordered successfully."}


# ==========================================
# 8. SOCIAL LINKS CRUD
# ==========================================
@router.get("/social-links", response_model=List[SocialLinkResponseSchema])
def list_social_links(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    return db.query(SocialLink).order_by(SocialLink.display_order.asc()).all()


@router.post("/social-links", response_model=SocialLinkResponseSchema, status_code=status.HTTP_201_CREATED)
def create_social_link(
    payload: SocialLinkCreateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    link = SocialLink(**payload.model_dump())
    db.add(link)
    log_action(db, admin["username"], "social_link", str(link.id), "CREATE", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return link


@router.put("/social-links/{link_id}", response_model=SocialLinkResponseSchema)
def update_social_link(
    link_id: uuid.UUID,
    payload: SocialLinkUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    link = db.query(SocialLink).filter(SocialLink.id == link_id).first()
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Social link not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(link, key, val)

    log_action(db, admin["username"], "social_link", str(link.id), "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return link


@router.delete("/social-links/{link_id}", status_code=status.HTTP_200_OK)
def delete_social_link(
    link_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    link = db.query(SocialLink).filter(SocialLink.id == link_id).first()
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Social link not found")

    db.delete(link)
    log_action(db, admin["username"], "social_link", str(link_id), "DELETE", {"platform": link.platform})
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Social link deleted successfully."}


@router.post("/social-links/reorder", status_code=status.HTTP_200_OK)
def reorder_social_links(
    payload: ReorderRequest,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    for item in payload.orders:
        db.query(SocialLink).filter(SocialLink.id == uuid.UUID(item.id)).update({"display_order": item.display_order})
    log_action(db, admin["username"], "social_link", "batch", "REORDER", payload.model_dump())
    _commit_and_publish(db, admin["username"])
    return {"success": True, "message": "Social links reordered successfully."}


# ==========================================
# 9. SITE SETTINGS
# ==========================================
@router.get("/settings", response_model=SiteSettingsResponseSchema)
def get_site_settings(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    settings_obj = db.query(SiteSettings).filter(SiteSettings.id == "default").first()
    if not settings_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Site settings not found")
    return settings_obj


@router.put("/settings", response_model=SiteSettingsResponseSchema)
def update_site_settings(
    payload: SiteSettingsUpdateSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    settings_obj = db.query(SiteSettings).filter(SiteSettings.id == "default").first()
    if not settings_obj:
        settings_obj = SiteSettings(
            id="default",
            hero_headline="",
            hero_subtitle="",
            cta_primary_text="Projects",
            cta_primary_link="/projects",
            cta_secondary_text="Contact",
            cta_secondary_link="/contact",
            supporting_text="",
            availability_status="Available",
            showcase_image="",
            showcase_alt="",
            stats=[],
        )
        db.add(settings_obj)

    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        if hasattr(val, "value"):
            val = val.value
        setattr(settings_obj, key, val)

    log_action(db, admin["username"], "site_settings", "default", "UPDATE", update_data)
    _commit_and_publish(db, admin["username"])
    return settings_obj


# ==========================================
# 10. DEPLOYMENTS & AUDIT TRAILS
# ==========================================
@router.get("/deployments", response_model=List[DeploymentJobResponseSchema])
def list_deployments(
    limit: int = Query(default=10, le=50),
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    return (
        db.query(DeploymentJob)
        .order_by(DeploymentJob.created_at.desc())
        .limit(limit)
        .all()
    )


@router.post("/deployments/trigger", response_model=DeploymentJobResponseSchema, status_code=status.HTTP_202_ACCEPTED)
def trigger_manual_deployment(
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    _commit_and_publish(db, admin["username"], trigger_source="manual_admin_trigger", force=True)
    job = (
        db.query(DeploymentJob)
        .order_by(DeploymentJob.created_at.desc())
        .first()
    )
    if not job:
        raise HTTPException(status_code=500, detail="Failed to initialize deployment job")
    log_action(db, admin["username"], "deployment", str(job.id), "TRIGGER", {"version": job.content_version})
    db.commit()
    return job


@router.get("/audit-logs", response_model=List[AuditLogResponseSchema])
def list_audit_logs(
    limit: int = Query(default=50, le=100),
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    return (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )


# ---------------- Media Assets Upload ----------------
@router.post("/media/upload", response_model=MediaUploadResponseSchema, status_code=status.HTTP_201_CREATED)
async def upload_media_asset(
    file: UploadFile = File(...),
    folder: str = Form("projects"),
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    if folder not in ALLOWED_FOLDERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid folder '{folder}'. Permitted folders: {', '.join(sorted(ALLOWED_FOLDERS))}",
        )

    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
    CHUNK_SIZE = 64 * 1024  # 64 KB

    file_bytes = bytearray()
    while True:
        chunk = await file.read(CHUNK_SIZE)
        if not chunk:
            break
        file_bytes.extend(chunk)
        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File exceeds maximum allowed size of 5 MB.",
            )

    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    try:
        result = await storage_service.upload_asset(
            file_bytes=bytes(file_bytes),
            original_filename=file.filename or "asset",
            declared_content_type=file.content_type or "",
            folder=folder,
        )
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve),
        )
    except RuntimeError as exc:
        cms_logger.error(
            "Media upload storage error method=POST path=/api/admin/cms/media/upload exception_class=%s",
            type(exc).__name__,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Media upload failed due to an internal storage error.",
        ) from None

    # Log action to audit ledger
    log_action(
        db,
        admin["username"],
        "media_asset",
        result["filename"],
        "UPLOAD",
        {
            "folder": folder,
            "size_bytes": result["size_bytes"],
            "url": result["url"],
            "provider": result["storage_provider"],
        },
    )
    db.commit()

    return result
