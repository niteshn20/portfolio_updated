import asyncio
import os
import re
import uuid
from pathlib import Path
from typing import Dict, Any, Tuple
import boto3
from botocore.config import Config
import defusedxml.ElementTree as ET
from app.core.config import settings

# Strict allowlist of permitted folders
ALLOWED_FOLDERS = {"projects", "profile", "settings"}

# Supported formats and their MIME types
SUPPORTED_MIME_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/webp": ".webp",
    "image/svg+xml": ".svg",
}

# Magic byte signatures for binary formats
MAGIC_SIGNATURES = {
    "image/png": [b"\x89PNG\r\n\x1a\n"],
    "image/jpeg": [b"\xff\xd8\xff"],
    "image/webp": [b"RIFF"],  # Checked with WEBP at offset 8
}

# Forbidden SVG tags (case-insensitive and namespace-stripped)
FORBIDDEN_SVG_TAGS = {
    "script",
    "foreignobject",
    "iframe",
    "object",
    "embed",
    "animate",
    "set",
    "use",
    "audio",
    "video",
    "applet",
    "meta",
    "link",
}

# Dangerous patterns for style tags, inline style attributes, and attributes
DANGEROUS_STYLE_PATTERNS = [
    re.compile(r"url\s*\(", re.IGNORECASE),
    re.compile(r"@import", re.IGNORECASE),
    re.compile(r"expression\s*\(", re.IGNORECASE),
    re.compile(r"-moz-binding", re.IGNORECASE),
    re.compile(r"behavior\s*:", re.IGNORECASE),
    re.compile(r"javascript\s*:", re.IGNORECASE),
    re.compile(r"vbscript\s*:", re.IGNORECASE),
]

# Path to frontend public directory for safe local development uploads
FRONTEND_UPLOADS_BASE = (
    Path(__file__).resolve().parent.parent.parent.parent
    / "frontend"
    / "public"
    / "images"
    / "uploads"
)


class StorageService:
    def __init__(self):
        self.is_configured = bool(
            settings.R2_ACCESS_KEY_ID
            and settings.R2_SECRET_ACCESS_KEY
            and settings.R2_BUCKET_NAME
            and settings.R2_ACCOUNT_ID
        )

        if self.is_configured:
            # S3 client configured specifically for Cloudflare R2
            endpoint_url = f"https://{settings.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
            self.client = boto3.client(
                "s3",
                endpoint_url=endpoint_url,
                aws_access_key_id=settings.R2_ACCESS_KEY_ID,
                aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
                region_name="auto",
                config=Config(
                    signature_version="s3v4",
                    retries={"max_attempts": 3, "mode": "standard"},
                ),
            )
        else:
            self.client = None

    def validate_magic_bytes(self, file_bytes: bytes, declared_content_type: str) -> str:
        """
        Validates raw byte signatures against the declared content type.
        Prevents executable files masquerading with image extensions.
        Returns the canonical verified MIME type.
        """
        if len(file_bytes) < 12:
            raise ValueError("File is too small to be a valid image.")

        # PNG validation
        if file_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            return "image/png"

        # JPEG validation
        if file_bytes.startswith(b"\xff\xd8\xff"):
            return "image/jpeg"

        # WebP validation: 'RIFF' .... 'WEBP'
        if file_bytes.startswith(b"RIFF") and file_bytes[8:12] == b"WEBP":
            return "image/webp"

        # SVG validation
        if declared_content_type == "image/svg+xml" or self._is_svg_text(file_bytes[:1024]):
            self.sanitize_svg(file_bytes)
            return "image/svg+xml"

        raise ValueError(
            "Unsupported or invalid image file content. Expected PNG, JPG, WebP, or SVG."
        )

    def _is_svg_text(self, sample_bytes: bytes) -> bool:
        """Heuristic check for SVG text header."""
        try:
            text = sample_bytes.decode("utf-8", errors="ignore").strip().lower()
            return "<svg" in text or "<?xml" in text
        except Exception:
            return False

    def sanitize_svg(self, svg_bytes: bytes) -> None:
        """
        Performs rigorous security inspection on SVG XML content.
        Rejects XML processing instructions, DTD/entity declarations,
        forbidden elements, event handlers, and dangerous CSS expressions.
        """
        try:
            raw_text = svg_bytes.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError("SVG file is not valid UTF-8 encoded text.")

        lower_raw = raw_text.lower()

        # 1. Reject XML Processing Instructions (e.g. <?xml-stylesheet ...?>)
        # Standard <?xml version="1.0" ...?> is allowed; reject other processing instructions
        pi_matches = re.findall(r"<\?([a-zA-Z0-9_\-]+)", raw_text)
        for pi in pi_matches:
            if pi.lower() != "xml":
                raise ValueError(f"SVG rejected: Forbidden XML processing instruction '<?{pi}'.")

        # 2. Reject DTD and Entity Declarations (XXE defense)
        if "<!doctype" in lower_raw or "<!entity" in lower_raw:
            raise ValueError("SVG rejected: DTD and custom entity declarations are prohibited.")

        # 3. Parse with safe XML parser (defusedxml defends against expansion bombs)
        try:
            root = ET.fromstring(svg_bytes)
        except Exception as e:
            raise ValueError(f"SVG rejected: Malformed XML structure ({e}).")

        # 4. Traverse XML nodes and inspect tags and attributes
        for elem in root.iter():
            # Strip XML namespace: '{http://www.w3.org/2000/svg}script' -> 'script'
            tag = elem.tag
            if "}" in tag:
                tag = tag.split("}", 1)[1]
            tag = tag.lower()

            if tag in FORBIDDEN_SVG_TAGS:
                raise ValueError(
                    f"SVG rejected: Unsafe element '<{tag}>' detected."
                )

            # Check style element content
            if tag == "style" and elem.text:
                for pattern in DANGEROUS_STYLE_PATTERNS:
                    if pattern.search(elem.text):
                        raise ValueError(
                            f"SVG rejected: Unsafe CSS expression detected in <style> block."
                        )

            # Inspect all attributes
            for attr_name, attr_val in elem.attrib.items():
                attr_name_clean = attr_name.lower()
                if "}" in attr_name_clean:
                    attr_name_clean = attr_name_clean.split("}", 1)[1]

                # Event handlers (onload, onerror, onclick, etc.)
                if attr_name_clean.startswith("on"):
                    raise ValueError(
                        f"SVG rejected: Event handler attribute '{attr_name_clean}' is forbidden."
                    )

                # Inspect attribute values for script URIs or external links
                val_lower = str(attr_val).strip().lower()
                if "javascript:" in val_lower or "vbscript:" in val_lower:
                    raise ValueError(
                        f"SVG rejected: Script URI detected in attribute '{attr_name_clean}'."
                    )

                # Disallow external resource loading in href / xlink:href / src
                if attr_name_clean in ("href", "xlink:href", "src"):
                    if val_lower.startswith(("http://", "https://", "//", "ftp://")):
                        raise ValueError(
                            f"SVG rejected: External resource reference '{val_lower}' in '{attr_name_clean}'."
                        )

                # Check inline style attribute
                if attr_name_clean == "style":
                    for pattern in DANGEROUS_STYLE_PATTERNS:
                        if pattern.search(val_lower):
                            raise ValueError(
                                f"SVG rejected: Unsafe CSS in style attribute: '{val_lower}'."
                            )

    def _generate_safe_key(self, folder: str, original_filename: str, canonical_ext: str) -> Tuple[str, str]:
        """
        Generates a collision-resistant, randomized storage key and filename.
        Never trusts raw user filenames.
        """
        stem = Path(original_filename).stem if original_filename else "asset"
        # Sanitize slug: alphanumeric and hyphens only, max 20 chars
        safe_slug = re.sub(r"[^a-zA-Z0-9]+", "-", stem).strip("-")[:20]
        if not safe_slug:
            safe_slug = "asset"

        unique_id = uuid.uuid4().hex[:12]
        filename = f"{safe_slug}_{unique_id}{canonical_ext}"
        storage_key = f"{folder}/{filename}"
        return storage_key, filename

    def _sync_put_object_r2(self, key: str, file_bytes: bytes, content_type: str) -> None:
        """Synchronous boto3 S3 call executed in worker thread pool."""
        self.client.put_object(
            Bucket=settings.R2_BUCKET_NAME,
            Key=key,
            Body=file_bytes,
            ContentType=content_type,
            CacheControl="public, max-age=31536000, immutable",
        )

    async def upload_asset(
        self,
        file_bytes: bytes,
        original_filename: str,
        declared_content_type: str,
        folder: str,
    ) -> Dict[str, Any]:
        """
        Validates and uploads an image asset.
        Uses Cloudflare R2 when configured; falls back to local Vite-served directory in development.
        Strictly raises an error if R2 is unconfigured in production.
        """
        if folder not in ALLOWED_FOLDERS:
            raise ValueError(f"Invalid folder '{folder}'. Permitted: {', '.join(sorted(ALLOWED_FOLDERS))}")

        # 1. Validate magic bytes and SVG safety
        canonical_mime = self.validate_magic_bytes(file_bytes, declared_content_type)
        ext = SUPPORTED_MIME_TYPES[canonical_mime]
        storage_key, filename = self._generate_safe_key(folder, original_filename, ext)

        # 2. Production Environment Check
        if not self.is_configured:
            if settings.is_production:
                raise RuntimeError(
                    "FATAL: Cloudflare R2 credentials (R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, "
                    "R2_SECRET_ACCESS_KEY, R2_BUCKET_NAME) are required in production."
                )

            # Local development fallback: write to frontend/public/images/uploads/{folder}/
            target_dir = FRONTEND_UPLOADS_BASE / folder
            target_dir.mkdir(parents=True, exist_ok=True)
            target_path = target_dir / filename

            with open(target_path, "wb") as f:
                f.write(file_bytes)

            public_url = f"/images/uploads/{folder}/{filename}"
            return {
                "url": public_url,
                "filename": filename,
                "content_type": canonical_mime,
                "size_bytes": len(file_bytes),
                "storage_provider": "local_dev",
            }

        # 3. Cloudflare R2 Upload (Offloaded to worker thread pool)
        await asyncio.to_thread(self._sync_put_object_r2, storage_key, file_bytes, canonical_mime)

        # 4. Construct Public CDN URL
        if settings.R2_PUBLIC_URL:
            base_url = settings.R2_PUBLIC_URL.rstrip("/")
            public_url = f"{base_url}/{storage_key}"
        else:
            public_url = f"https://{settings.R2_BUCKET_NAME}.r2.cloudflarestorage.com/{storage_key}"

        return {
            "url": public_url,
            "filename": filename,
            "content_type": canonical_mime,
            "size_bytes": len(file_bytes),
            "storage_provider": "r2",
        }


storage_service = StorageService()
