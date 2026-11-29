"""Environment-backed API settings with safe local defaults."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    models_dir: Path = PROJECT_ROOT / "models"
    hf_token: str | None = field(default=None, repr=False)
    hf_model_repo: str | None = None
    hf_model_revision: str | None = None
    hf_checkpoint_sha256: str | None = None
    hf_vocabulary_sha256: str | None = None
    hf_model_config_sha256: str | None = None
    hf_artifact_config_error: str | None = field(default=None, repr=False)
    max_input_characters: int = 20_000
    max_request_body_bytes: int = 128 * 1024
    max_upload_file_bytes: int = 5 * 1024 * 1024
    max_upload_body_bytes: int = (5 * 1024 * 1024) + (128 * 1024)
    cors_origins: tuple[str, ...] = (
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    )

    @classmethod
    def from_environment(cls) -> "Settings":
        models_dir = Path(os.getenv("FAKE_JOB_TRAP_MODELS_DIR", str(PROJECT_ROOT / "models")))
        hf_token = os.getenv("HF_TOKEN")
        hf_model_repo = os.getenv("HF_MODEL_REPO")
        hf_model_revision = os.getenv("HF_MODEL_REVISION")
        hf_checkpoint_sha256 = os.getenv("HF_MODEL_SHA256_CHECKPOINT")
        hf_vocabulary_sha256 = os.getenv("HF_MODEL_SHA256_VOCABULARY")
        hf_model_config_sha256 = os.getenv("HF_MODEL_SHA256_CONFIG")
        hf_values = (
            hf_token,
            hf_model_repo,
            hf_model_revision,
            hf_checkpoint_sha256,
            hf_vocabulary_sha256,
            hf_model_config_sha256,
        )
        artifact_config_error = None
        if any(value is not None for value in hf_values):
            if not all(value and value.strip() for value in hf_values):
                artifact_config_error = "Private model artifact configuration is incomplete."
            elif not re.fullmatch(r"[0-9a-fA-F]{40}", hf_model_revision or ""):
                artifact_config_error = "HF_MODEL_REVISION must be a full 40-character commit hash."
            elif any(
                not re.fullmatch(r"[0-9a-fA-F]{64}", value or "")
                for value in (hf_checkpoint_sha256, hf_vocabulary_sha256, hf_model_config_sha256)
            ):
                artifact_config_error = "Each private model artifact checksum must be a 64-character SHA-256 hex digest."
        configured_origins = os.getenv("CORS_ORIGINS")
        if configured_origins is None:
            production = (
                os.getenv("APP_ENV", "").casefold() == "production"
                or os.getenv("RENDER", "").casefold() == "true"
            )
            if production:
                raise ValueError("CORS_ORIGINS must be set to the deployed frontend origin in production.")
            cors_origins = cls.cors_origins
        else:
            cors_origins = tuple(
                origin.strip().rstrip("/")
                for origin in configured_origins.split(",")
                if origin.strip()
            )
            if not cors_origins or "*" in cors_origins:
                raise ValueError("CORS_ORIGINS must contain exact origins and cannot contain '*'.")
            for origin in cors_origins:
                parsed = urlsplit(origin)
                if (
                    parsed.scheme not in {"http", "https"}
                    or not parsed.netloc
                    or parsed.path
                    or parsed.query
                    or parsed.fragment
                    or parsed.username
                    or parsed.password
                ):
                    raise ValueError("Each CORS origin must be an exact HTTP or HTTPS origin without a path.")
        try:
            max_characters = int(os.getenv("FAKE_JOB_TRAP_MAX_INPUT_CHARS", "20000"))
            max_body_bytes = int(os.getenv("FAKE_JOB_TRAP_MAX_BODY_BYTES", str(128 * 1024)))
            max_upload_bytes = int(
                os.getenv("FAKE_JOB_TRAP_MAX_UPLOAD_BYTES", str(5 * 1024 * 1024))
            )
            max_upload_body_bytes = int(
                os.getenv(
                    "FAKE_JOB_TRAP_MAX_UPLOAD_BODY_BYTES",
                    str((5 * 1024 * 1024) + (128 * 1024)),
                )
            )
        except ValueError as exc:
            raise ValueError("API size-limit settings must be integers.") from exc
        if min(max_characters, max_body_bytes, max_upload_bytes, max_upload_body_bytes) < 1:
            raise ValueError("API size limits must be positive.")
        return cls(
            models_dir=models_dir,
            hf_token=hf_token,
            hf_model_repo=hf_model_repo,
            hf_model_revision=hf_model_revision,
            hf_checkpoint_sha256=hf_checkpoint_sha256.casefold() if hf_checkpoint_sha256 else None,
            hf_vocabulary_sha256=hf_vocabulary_sha256.casefold() if hf_vocabulary_sha256 else None,
            hf_model_config_sha256=hf_model_config_sha256.casefold() if hf_model_config_sha256 else None,
            hf_artifact_config_error=artifact_config_error,
            max_input_characters=max_characters,
            max_request_body_bytes=max_body_bytes,
            max_upload_file_bytes=max_upload_bytes,
            max_upload_body_bytes=max_upload_body_bytes,
            cors_origins=cors_origins,
        )
