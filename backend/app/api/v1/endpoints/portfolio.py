from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.portfolio import (
    SiteSettings,
    Profile,
    Project,
    Experience,
    Education,
    SkillCategory,
    Certification,
    SocialLink,
)

router = APIRouter()


@router.get("/content")
def get_published_content(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Public, read-only endpoint returning the complete published portfolio snapshot.
    Used by:
    1. Cloudflare Pages build script to generate frontend/src/data/portfolio-content.json.
    2. React usePortfolioSync hook for silent background synchronization.
    Strictly filters out unpublished content and internal credentials.
    """
    # 1. Site Settings
    settings = db.query(SiteSettings).filter(SiteSettings.id == "default").first()
    settings_data = {
        "heroHeadline": settings.hero_headline if settings else "Machine Learning & Intelligent Systems Engineer",
        "heroSubtitle": settings.hero_subtitle if settings else "",
        "ctaPrimaryText": settings.cta_primary_text if settings else "Explore Projects",
        "ctaPrimaryLink": settings.cta_primary_link if settings else "/projects",
        "ctaSecondaryText": settings.cta_secondary_text if settings else "Start Conversation",
        "ctaSecondaryLink": settings.cta_secondary_link if settings else "/contact",
        "supportingText": settings.supporting_text if settings else "",
        "availabilityStatus": settings.availability_status if settings and hasattr(settings, "availability_status") else "Available",
        "showcaseImage": settings.showcase_image if settings else "/images/hero/hero-showcase.svg",
        "showcaseAlt": settings.showcase_alt if settings else "Hero showcase visualization",
        "stats": settings.stats if settings else [],
    }

    # 2. Profile
    profile = db.query(Profile).first()
    profile_data = {
        "name": profile.name if profile else "Nitesh",
        "role": profile.role if profile else "Machine Learning Engineer",
        "imageUrl": profile.image_url if profile else "/images/about/profile-monochrome.svg",
        "altText": profile.alt_text if profile else "Nitesh",
        "headline": profile.headline if profile else "",
        "bioParagraphs": profile.bio_paragraphs if profile else [],
        "technicalPillars": profile.technical_pillars if profile else [],
        "interests": profile.interests if profile else [],
        "journeyMilestones": profile.journey_milestones if profile else [],
    }

    # 3. Projects (Published only, ordered)
    projects = (
        db.query(Project)
        .filter(Project.is_published.is_(True))
        .order_by(Project.display_order.asc())
        .all()
    )
    projects_data = [
        {
            "id": p.id,
            "title": p.title,
            "category": p.category,
            "shortDescription": p.short_description,
            "fullDescription": p.full_description,
            "technologies": p.technologies or [],
            "image": p.image_url,
            "altText": p.alt_text,
            "githubUrl": p.github_url,
            "liveUrl": p.live_url or p.github_url,
            "featured": p.is_featured,
            "highlights": p.highlights or [],
        }
        for p in projects
    ]

    # 4. Experiences (Published only, ordered)
    experiences = (
        db.query(Experience)
        .filter(Experience.is_published.is_(True))
        .order_by(Experience.display_order.asc())
        .all()
    )
    experiences_data = [
        {
            "id": e.id,
            "role": e.role,
            "organization": e.organization,
            "location": e.location,
            "period": e.period,
            "description": e.description or [],
            "technologies": e.technologies or [],
        }
        for e in experiences
    ]

    # 5. Educations (Published only, ordered)
    educations = (
        db.query(Education)
        .filter(Education.is_published.is_(True))
        .order_by(Education.display_order.asc())
        .all()
    )
    educations_data = [
        {
            "id": str(edu.id),
            "degree": edu.degree,
            "field": edu.field,
            "institution": edu.institution,
            "period": edu.period,
            "grade": edu.grade,
            "details": edu.details or [],
        }
        for edu in educations
    ]

    # 6. Skill Categories & Skills
    categories = (
        db.query(SkillCategory)
        .order_by(SkillCategory.display_order.asc())
        .all()
    )
    categories_data = [
        {
            "id": cat.id,
            "title": cat.title,
            "description": cat.description,
            "skills": [
                {"name": s.name, "level": s.level}
                for s in sorted(cat.skills, key=lambda x: x.display_order)
            ],
        }
        for cat in categories
    ]

    # 7. Certifications (Published only, ordered)
    certifications = (
        db.query(Certification)
        .filter(Certification.is_published.is_(True))
        .order_by(Certification.display_order.asc())
        .all()
    )
    certifications_data = [
        {
            "id": c.id,
            "title": c.title,
            "issuer": c.issuer,
            "date": c.date,
            "type": c.type,
            "description": c.description,
        }
        for c in certifications
    ]

    # 8. Social Links
    social_links = (
        db.query(SocialLink)
        .order_by(SocialLink.display_order.asc())
        .all()
    )
    socials_data = [
        {
            "platform": s.platform,
            "url": s.url,
            "iconName": s.icon_name,
            "label": s.label,
        }
        for s in social_links
    ]

    return {
        "siteSettings": settings_data,
        "profile": profile_data,
        "projects": projects_data,
        "experiences": experiences_data,
        "educations": educations_data,
        "skillCategories": categories_data,
        "certifications": certifications_data,
        "socialLinks": socials_data,
    }
