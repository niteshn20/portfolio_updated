import logging
import time
from datetime import datetime, timezone
from typing import Optional
import httpx
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.cms_meta import DeploymentJob

logger = logging.getLogger(__name__)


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


def execute_deployment_job(db: Session, job: Optional[DeploymentJob]) -> Optional[DeploymentJob]:
    """
    Executes the deployment trigger:
    1. If CLOUDFLARE_DEPLOY_HOOK_URL is configured, fires an HTTP POST with retries and exponential backoff.
       On acceptance (HTTP 200/201/202), marks job as TRIGGERED (since Cloudflare builds asynchronously).
    2. In local dev without hook, marks job as SUCCESS.
    3. In production without hook, marks job as FAILED with actionable configuration error.
    """
    if not job:
        return None

    job.started_at = datetime.now(timezone.utc)
    hook_url = settings.CLOUDFLARE_DEPLOY_HOOK_URL

    if not hook_url or not hook_url.strip():
        if settings.ENVIRONMENT == "development":
            # Local development mode: snapshot written locally
            job.status = "SUCCESS"
            job.completed_at = datetime.now(timezone.utc)
            job.error_message = None
            logger.info(f"[DeployService] Local dev: Deployment job {job.id} marked SUCCESS.")
        else:
            # Production environment missing deploy hook
            job.status = "FAILED"
            job.completed_at = datetime.now(timezone.utc)
            job.error_message = (
                "CLOUDFLARE_DEPLOY_HOOK_URL is not configured in production environment. "
                "Cloudflare Pages static assets cannot be refreshed."
            )
            logger.warning(f"[DeployService] {job.error_message}")
        db.flush()
        return job

    max_retries = 3
    base_delay = 0.5
    last_error = None

    for attempt in range(max_retries):
        try:
            job.retry_count = attempt
            with httpx.Client(timeout=15.0) as client:
                res = client.post(hook_url.strip())
                if res.status_code in (200, 201, 202):
                    # Hook accepted by Cloudflare Pages: mark as TRIGGERED (not SUCCESS, since Cloudflare builds asynchronously)
                    job.status = "TRIGGERED"
                    job.error_message = None
                    logger.info(
                        f"[DeployService] Cloudflare deploy hook triggered successfully "
                        f"(HTTP {res.status_code}) on attempt {attempt + 1}."
                    )
                    db.flush()
                    return job
                else:
                    last_error = f"Cloudflare hook returned HTTP {res.status_code}: {res.text[:200]}"
                    logger.warning(
                        f"[DeployService] Hook returned HTTP {res.status_code} (attempt {attempt + 1}): {last_error}"
                    )
        except Exception as exc:
            last_error = f"Network failure firing deploy hook: {str(exc)[:200]}"
            logger.warning(f"[DeployService] Hook trigger exception (attempt {attempt + 1}): {last_error}")

        if attempt < max_retries - 1:
            time.sleep(base_delay * (2 ** attempt))

    job.status = "FAILED"
    job.completed_at = datetime.now(timezone.utc)
    job.error_message = last_error
    logger.error(f"[DeployService] Deployment job {job.id} FAILED after {max_retries} attempts: {last_error}")
    db.flush()
    return job
