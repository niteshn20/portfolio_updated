import uuid
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


# ---------------- Projects ----------------
class ProjectCreateSchema(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9-]+$", min_length=2, max_length=100)
    title: str = Field(..., min_length=2, max_length=255)
    category: str = Field(..., min_length=2, max_length=100)
    short_description: str = Field(..., min_length=5)
    full_description: str = Field(..., min_length=5)
    technologies: List[str] = Field(default_factory=list)
    image_url: str = Field(default="/images/projects/placeholder.svg")
    alt_text: str = Field(default="")
    github_url: str = Field(default="")
    live_url: Optional[str] = None
    is_featured: bool = False
    is_published: bool = True
    display_order: int = 0
    highlights: List[str] = Field(default_factory=list)


class ProjectUpdateSchema(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    short_description: Optional[str] = None
    full_description: Optional[str] = None
    technologies: Optional[List[str]] = None
    image_url: Optional[str] = None
    alt_text: Optional[str] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    is_featured: Optional[bool] = None
    is_published: Optional[bool] = None
    display_order: Optional[int] = None
    highlights: Optional[List[str]] = None


class ProjectResponseSchema(ProjectCreateSchema):
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReorderItem(BaseModel):
    id: str
    display_order: int


class ReorderRequest(BaseModel):
    orders: List[ReorderItem]


# ---------------- Profile ----------------
class ProfileUpdateSchema(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    image_url: Optional[str] = None
    alt_text: Optional[str] = None
    headline: Optional[str] = None
    bio_paragraphs: Optional[List[str]] = None
    technical_pillars: Optional[List[Dict[str, str]]] = None
    interests: Optional[List[str]] = None
    journey_milestones: Optional[List[Dict[str, str]]] = None


class ProfileResponseSchema(BaseModel):
    id: uuid.UUID
    name: str
    role: str
    image_url: str
    alt_text: str
    headline: str
    bio_paragraphs: List[str]
    technical_pillars: List[Dict[str, str]]
    interests: List[str]
    journey_milestones: List[Dict[str, str]]
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------------- Skills & Categories ----------------
class SkillCreateSchema(BaseModel):
    category_id: str
    name: str = Field(..., min_length=1, max_length=100)
    level: Optional[str] = None
    display_order: int = 0


class SkillUpdateSchema(BaseModel):
    category_id: Optional[str] = None
    name: Optional[str] = None
    level: Optional[str] = None
    display_order: Optional[int] = None


class SkillResponseSchema(BaseModel):
    id: uuid.UUID
    category_id: str
    name: str
    level: Optional[str] = None
    display_order: int

    model_config = ConfigDict(from_attributes=True)


class CategoryCreateSchema(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9-]+$", min_length=2, max_length=100)
    title: str = Field(..., min_length=2, max_length=255)
    description: str = ""
    display_order: int = 0


class CategoryWithSkillsResponseSchema(BaseModel):
    id: str
    title: str
    description: str
    display_order: int
    skills: List[SkillResponseSchema] = []

    model_config = ConfigDict(from_attributes=True)


# ---------------- Experience ----------------
class ExperienceCreateSchema(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9-]+$", min_length=2, max_length=100)
    role: str = Field(..., min_length=2, max_length=255)
    organization: str = Field(..., min_length=2, max_length=255)
    location: str = ""
    period: str = Field(..., min_length=2, max_length=100)
    description: List[str] = Field(default_factory=list)
    technologies: List[str] = Field(default_factory=list)
    display_order: int = 0
    is_published: bool = True


class ExperienceUpdateSchema(BaseModel):
    role: Optional[str] = None
    organization: Optional[str] = None
    location: Optional[str] = None
    period: Optional[str] = None
    description: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    display_order: Optional[int] = None
    is_published: Optional[bool] = None


class ExperienceResponseSchema(ExperienceCreateSchema):
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------------- Education ----------------
class EducationCreateSchema(BaseModel):
    degree: str = Field(..., min_length=2, max_length=255)
    field: str = Field(..., min_length=2, max_length=255)
    institution: str = Field(..., min_length=2, max_length=255)
    period: str = Field(..., min_length=2, max_length=100)
    grade: Optional[str] = None
    details: List[str] = Field(default_factory=list)
    display_order: int = 0
    is_published: bool = True


class EducationUpdateSchema(BaseModel):
    degree: Optional[str] = None
    field: Optional[str] = None
    institution: Optional[str] = None
    period: Optional[str] = None
    grade: Optional[str] = None
    details: Optional[List[str]] = None
    display_order: Optional[int] = None
    is_published: Optional[bool] = None


class EducationResponseSchema(EducationCreateSchema):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)


# ---------------- Certifications ----------------
class CertificationCreateSchema(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9-]+$", min_length=2, max_length=100)
    title: str = Field(..., min_length=2, max_length=255)
    issuer: str = Field(..., min_length=2, max_length=255)
    date: str = Field(..., min_length=2, max_length=100)
    type: str = "Certification"
    description: str = ""
    display_order: int = 0
    is_published: bool = True


class CertificationUpdateSchema(BaseModel):
    title: Optional[str] = None
    issuer: Optional[str] = None
    date: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    display_order: Optional[int] = None
    is_published: Optional[bool] = None


class CertificationResponseSchema(CertificationCreateSchema):
    model_config = ConfigDict(from_attributes=True)


# ---------------- Social Links ----------------
class SocialLinkCreateSchema(BaseModel):
    platform: str = Field(..., min_length=1, max_length=100)
    url: str = Field(..., min_length=3, max_length=255)
    icon_name: str = Field(..., min_length=1, max_length=100)
    label: str = ""
    display_order: int = 0


class SocialLinkUpdateSchema(BaseModel):
    platform: Optional[str] = None
    url: Optional[str] = None
    icon_name: Optional[str] = None
    label: Optional[str] = None
    display_order: Optional[int] = None


class SocialLinkResponseSchema(SocialLinkCreateSchema):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)


# ---------------- Site Settings ----------------
class AvailabilityStatusEnum(str, Enum):
    AVAILABLE = "Available"
    UNAVAILABLE = "Unavailable"
    OPEN_TO_WORK = "Open to Work"
    OPEN_TO_OPPORTUNITIES = "Open to Opportunities"
    FREELANCING = "Freelancing"
    CURRENTLY_WORKING = "Currently Working"


class SiteSettingsUpdateSchema(BaseModel):
    hero_headline: Optional[str] = None
    hero_subtitle: Optional[str] = None
    cta_primary_text: Optional[str] = None
    cta_primary_link: Optional[str] = None
    cta_secondary_text: Optional[str] = None
    cta_secondary_link: Optional[str] = None
    supporting_text: Optional[str] = None
    availability_status: Optional[AvailabilityStatusEnum] = None
    showcase_image: Optional[str] = None
    showcase_alt: Optional[str] = None
    stats: Optional[List[Dict[str, str]]] = None


class SiteSettingsResponseSchema(BaseModel):
    id: str
    hero_headline: str
    hero_subtitle: str
    cta_primary_text: str
    cta_primary_link: str
    cta_secondary_text: str
    cta_secondary_link: str
    supporting_text: str
    availability_status: str = "Available"
    showcase_image: str
    showcase_alt: str
    stats: List[Dict[str, str]]
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------------- Deployments & Audit ----------------
class DeploymentJobResponseSchema(BaseModel):
    id: uuid.UUID
    content_version: int
    status: str
    trigger_source: str
    cloudflare_build_id: Optional[str] = None
    error_message: Optional[str] = None
    retry_count: int
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AuditLogResponseSchema(BaseModel):
    id: uuid.UUID
    admin_username: str
    resource_type: str
    resource_id: str
    action: str
    change_metadata: Dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OverviewStatsResponseSchema(BaseModel):
    total_projects: int
    published_projects: int
    draft_projects: int
    total_skills: int
    total_experiences: int
    total_certifications: int
    last_content_version: int
    latest_update: Optional[datetime] = None
    latest_audit_logs: List[AuditLogResponseSchema] = []
    latest_deployment: Optional[DeploymentJobResponseSchema] = None


# ---------------- Account & Security ----------------
class ChangePasswordSchema(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


# ---------------- Media Assets ----------------
class MediaUploadResponseSchema(BaseModel):
    url: str
    filename: str
    content_type: str
    size_bytes: int
    storage_provider: str
