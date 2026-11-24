"""
Tests for StorageService supporting Supabase Storage S3-compatible API and Cloudflare R2 backward compatibility.
All tests use local mocks or fixtures without making external network calls.
"""

import os
import pytest
from unittest.mock import patch, MagicMock
from app.core.config import Settings
from app.services.storage import StorageService, ALLOWED_FOLDERS


def test_storage_service_initialization_with_supabase_config(monkeypatch):
    """Verifies that StorageService initializes boto3 client with Supabase S3 endpoint and path-style addressing."""
    custom_endpoint = "https://myprojectref123.supabase.co/storage/v1/s3"
    custom_region = "us-east-1"
    custom_key = "s3_access_key_123"
    custom_secret = "s3_secret_key_456"
    custom_bucket = "portfolio-media"

    with patch("app.services.storage.settings") as mock_settings, \
         patch("app.services.storage.boto3.client") as mock_boto_client:
        mock_settings.STORAGE_PROVIDER = "supabase"
        mock_settings.STORAGE_ENDPOINT_URL = custom_endpoint
        mock_settings.STORAGE_REGION = custom_region
        mock_settings.STORAGE_ACCESS_KEY_ID = custom_key
        mock_settings.STORAGE_SECRET_ACCESS_KEY = custom_secret
        mock_settings.STORAGE_BUCKET_NAME = custom_bucket
        mock_settings.R2_ACCESS_KEY_ID = None
        mock_settings.R2_SECRET_ACCESS_KEY = None
        mock_settings.R2_BUCKET_NAME = None
        mock_settings.R2_ACCOUNT_ID = None

        service = StorageService()

        assert service.is_configured is True
        assert service.provider == "supabase"
        assert service.bucket_name == custom_bucket
        assert service.endpoint_url == custom_endpoint
        assert service.region_name == custom_region

        # Verify boto3 client arguments
        mock_boto_client.assert_called_once()
        args, kwargs = mock_boto_client.call_args
        assert args[0] == "s3"
        assert kwargs["endpoint_url"] == custom_endpoint
        assert kwargs["aws_access_key_id"] == custom_key
        assert kwargs["aws_secret_access_key"] == custom_secret
        assert kwargs["region_name"] == custom_region

        # Verify SigV4 and Path-style addressing in botocore Config
        botocore_config = kwargs["config"]
        assert botocore_config.signature_version == "s3v4"
        assert botocore_config.s3["addressing_style"] == "path"


@pytest.mark.anyio
async def test_supabase_storage_public_url_generation():
    """Verifies public URL generation with explicit STORAGE_PUBLIC_URL and fallback endpoint."""
    with patch("app.services.storage.settings") as mock_settings, \
         patch("app.services.storage.boto3.client") as mock_boto_client:
        mock_client_instance = MagicMock()
        mock_boto_client.return_value = mock_client_instance

        mock_settings.STORAGE_PROVIDER = "supabase"
        mock_settings.STORAGE_ENDPOINT_URL = "https://testref123.supabase.co/storage/v1/s3"
        mock_settings.STORAGE_REGION = "eu-central-1"
        mock_settings.STORAGE_ACCESS_KEY_ID = "key"
        mock_settings.STORAGE_SECRET_ACCESS_KEY = "secret"
        mock_settings.STORAGE_BUCKET_NAME = "portfolio-media"
        mock_settings.STORAGE_PUBLIC_URL = "https://testref123.supabase.co/storage/v1/object/public/portfolio-media"
        mock_settings.R2_PUBLIC_URL = None
        mock_settings.is_production = True

        service = StorageService()
        png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32

        result = await service.upload_asset(
            file_bytes=png_bytes,
            original_filename="sample-photo.png",
            declared_content_type="image/png",
            folder="projects",
        )

        assert result["storage_provider"] == "supabase"
        assert result["content_type"] == "image/png"
        assert result["url"].startswith("https://testref123.supabase.co/storage/v1/object/public/portfolio-media/projects/")
        assert result["url"].endswith(".png")

        # Verify put_object was called with bucket and cache control
        mock_client_instance.put_object.assert_called_once()
        put_kwargs = mock_client_instance.put_object.call_args[1]
        assert put_kwargs["Bucket"] == "portfolio-media"
        assert put_kwargs["ContentType"] == "image/png"
        assert "max-age=31536000" in put_kwargs["CacheControl"]


@pytest.mark.anyio
async def test_supabase_storage_derived_public_url_fallback():
    """Verifies fallback public URL generation when STORAGE_PUBLIC_URL is omitted."""
    with patch("app.services.storage.settings") as mock_settings, \
         patch("app.services.storage.boto3.client") as mock_boto_client:
        mock_client_instance = MagicMock()
        mock_boto_client.return_value = mock_client_instance

        mock_settings.STORAGE_PROVIDER = "supabase"
        mock_settings.STORAGE_ENDPOINT_URL = "https://testref123.supabase.co/storage/v1/s3"
        mock_settings.STORAGE_REGION = "us-east-1"
        mock_settings.STORAGE_ACCESS_KEY_ID = "key"
        mock_settings.STORAGE_SECRET_ACCESS_KEY = "secret"
        mock_settings.STORAGE_BUCKET_NAME = "portfolio-media"
        mock_settings.STORAGE_PUBLIC_URL = None
        mock_settings.R2_PUBLIC_URL = None
        mock_settings.is_production = True

        service = StorageService()
        png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32

        result = await service.upload_asset(
            file_bytes=png_bytes,
            original_filename="sample-photo.png",
            declared_content_type="image/png",
            folder="profile",
        )

        assert result["storage_provider"] == "supabase"
        assert result["url"].startswith("https://testref123.supabase.co/storage/v1/object/public/portfolio-media/profile/")


def test_production_storage_validation_rejects_missing_supabase_credentials():
    """Verifies that validate_production_storage rejects missing Supabase credentials when provider is supabase."""
    test_settings = Settings(
        ENVIRONMENT="production",
        STORAGE_PROVIDER="supabase",
        STORAGE_ENDPOINT_URL=None,  # Missing
        STORAGE_ACCESS_KEY_ID=None,  # Missing
        STORAGE_SECRET_ACCESS_KEY=None,  # Missing
        STORAGE_BUCKET_NAME=None,  # Missing
    )

    with pytest.raises(ValueError, match="Production startup failed: Supabase Storage configuration missing"):
        test_settings.validate_production_storage()


def test_production_storage_validation_accepts_complete_supabase_credentials():
    """Verifies that validate_production_storage succeeds when Supabase credentials are complete."""
    test_settings = Settings(
        ENVIRONMENT="production",
        STORAGE_PROVIDER="supabase",
        STORAGE_ENDPOINT_URL="https://testref.supabase.co/storage/v1/s3",
        STORAGE_ACCESS_KEY_ID="valid_key",
        STORAGE_SECRET_ACCESS_KEY="valid_secret",
        STORAGE_BUCKET_NAME="portfolio-media",
    )
    # Should not raise
    test_settings.validate_production_storage()


def test_production_storage_validation_preserves_r2_validation():
    """Verifies that validate_production_storage enforces R2 credentials when STORAGE_PROVIDER=r2."""
    test_settings = Settings(
        ENVIRONMENT="production",
        STORAGE_PROVIDER="r2",
        R2_ACCOUNT_ID=None,
    )
    with pytest.raises(ValueError, match="Production startup failed: Cloudflare R2 credentials missing"):
        test_settings.validate_production_storage()


@pytest.mark.anyio
async def test_storage_validation_preserves_magic_bytes_and_svg_sanitization():
    """Verifies that magic byte and SVG security checks remain fully functional."""
    service = StorageService()

    # Executable disguised as PNG
    fake_png = b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff\x00\x00" + b"\x00" * 40
    with pytest.raises(ValueError, match="Unsupported or invalid image file content"):
        service.validate_magic_bytes(fake_png, "image/png")

    # Malicious SVG with script
    malicious_svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script><circle cx="5" cy="5" r="5"/></svg>'
    with pytest.raises(ValueError, match="Unsafe element '<script>'"):
        service.validate_magic_bytes(malicious_svg, "image/svg+xml")

    # Valid PNG
    valid_png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    assert service.validate_magic_bytes(valid_png, "image/png") == "image/png"
