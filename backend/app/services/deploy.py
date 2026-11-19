from datetime import datetime, timezone
from typing import Optional
import httpx
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.cms_meta import DeploymentJob


def enqueue_deployment_job(
    db: Session,
    content_version: int,
    trigger_source: str = "admin_save",
) -> DeploymentJob:
    """
    Creates or coalesces a deployment job in PostgreSQL.
    If a job is already PENDING, updates its content_version to avoid spamming builds.
    """
    pending_job = (
        db.query(DeploymentJob)
        .filter(DeploymentJob.status == "PENDING")
        .order_by(DeploymentJob.created_at.desc())
        .first()
    )

    if pending_job:
        pending_job.content_version = content_version
        pending_job.trigger_source = trigger_source
        db.flush()
        return pending_job

    job = DeploymentJob(
        content_version=content_version,
        status="PENDING",
        trigger_source=trigger_source,
    )
    db.add(job)
    db.flush()
    return job


def execute_deployment_job(db: Session, job: DeploymentJob) -> DeploymentJob:
    """
    Executes the deployment trigger:
    1. If CLOUDFLARE_DEPLOY_HOOK_URL is configured, fires an HTTP POST.
    2. Otherwise in local dev, completes the job immediately since snapshot was written locally.
    """
    job.started_at = datetime.now(timezone.utc)

    hook_url = settings.CLOUDFLARE_DEPLOY_HOOK_URL
    if not hook_url or not hook_url.strip():
        # Local development mode: snapshot already written to frontend/src/data
        job.status = "SUCCESS"
        job.completed_at = datetime.now(timezone.utc)
        job.error_message = None
        db.flush()
        return job

    try:
        job.status = "TRIGGERED"
        db.flush()

        with httpx.Client(timeout=10.0) as client:
            res = client.post(hook_url.strip())
            if res.status_code in (200, 201, 202):
                job.status = "SUCCESS"
                job.completed_at = datetime.now(timezone.utc)
                job.error_message = None
            else:
                job.status = "FAILED"
                job.error_message = f"Cloudflare hook returned HTTP {res.status_code}: {res.text[:200]}"
    except Exception as exc:
        job.status = "FAILED"
        job.error_message = f"Network failure firing deploy hook: {str(exc)[:200]}"

    db.flush()
    return job
