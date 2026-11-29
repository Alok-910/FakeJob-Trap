"""Fetch and verify the small, private inference artifact set at startup."""

from __future__ import annotations

import hashlib
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator

from ..config import Settings


class ArtifactDownloadError(RuntimeError):
    """Safe artifact error whose message never includes credentials or URLs."""


_ARTIFACTS = (
    ("bilstm_best.pt", "hf_checkpoint_sha256", 10 * 1024 * 1024),
    ("vocabulary.json", "hf_vocabulary_sha256", 2 * 1024 * 1024),
    ("model_config.json", "hf_model_config_sha256", 64 * 1024),
)


def remote_artifacts_enabled(settings: Settings) -> bool:
    """Return true only for a complete, valid private artifact configuration."""
    if settings.hf_artifact_config_error:
        raise ArtifactDownloadError(settings.hf_artifact_config_error)
    return any(
        value is not None
        for value in (
            settings.hf_token,
            settings.hf_model_repo,
            settings.hf_model_revision,
            settings.hf_checkpoint_sha256,
            settings.hf_vocabulary_sha256,
            settings.hf_model_config_sha256,
        )
    )


@contextmanager
def temporary_verified_artifacts(
    settings: Settings,
    *,
    downloader: Callable[..., str | os.PathLike[str]] | None = None,
) -> Iterator[Path]:
    """Download exactly three pinned files, verify them, then clean the cache.

    The directory exists only while the caller loads the model into memory.
    Hugging Face library errors are deliberately replaced with safe messages.
    """
    if settings.hf_artifact_config_error:
        raise ArtifactDownloadError(settings.hf_artifact_config_error)
    if not all(
        (
            settings.hf_token,
            settings.hf_model_repo,
            settings.hf_model_revision,
            settings.hf_checkpoint_sha256,
            settings.hf_vocabulary_sha256,
            settings.hf_model_config_sha256,
        )
    ):
        raise ArtifactDownloadError("Private model artifact configuration is incomplete.")

    if downloader is None:
        try:
            from huggingface_hub import hf_hub_download
        except ImportError:
            raise ArtifactDownloadError("The private artifact download dependency is unavailable.") from None
        downloader = hf_hub_download

    with tempfile.TemporaryDirectory(prefix="fake-job-trap-models-") as temporary_root:
        root = Path(temporary_root)
        cache_dir = root / "hf-cache"
        verified_dir = root / "verified"
        cache_dir.mkdir(mode=0o700)
        verified_dir.mkdir(mode=0o700)
        if os.name == "posix":
            os.chmod(root, 0o700)

        for filename, checksum_field, max_bytes in _ARTIFACTS:
            try:
                downloaded = Path(
                    downloader(
                        repo_id=settings.hf_model_repo,
                        filename=filename,
                        revision=settings.hf_model_revision,
                        token=settings.hf_token,
                        cache_dir=str(cache_dir),
                        etag_timeout=20,
                    )
                )
            except Exception:
                raise ArtifactDownloadError(
                    f"Could not download required model artifact '{filename}'."
                ) from None

            try:
                if not downloaded.is_file() or downloaded.stat().st_size > max_bytes:
                    raise ArtifactDownloadError(
                        f"Required model artifact '{filename}' is missing or exceeds its size limit."
                    )
                digest = hashlib.sha256()
                staged_file = verified_dir / f"{filename}.part"
                copied_size = 0
                with downloaded.open("rb") as artifact_file, staged_file.open("xb") as staged:
                    for block in iter(lambda: artifact_file.read(1024 * 1024), b""):
                        copied_size += len(block)
                        if copied_size > max_bytes:
                            raise ArtifactDownloadError(
                                f"Required model artifact '{filename}' exceeds its size limit."
                            )
                        digest.update(block)
                        staged.write(block)
                expected = getattr(settings, checksum_field)
                if digest.hexdigest() != expected:
                    raise ArtifactDownloadError(
                        f"SHA-256 verification failed for model artifact '{filename}'."
                    )
                staged_file.replace(verified_dir / filename)
            except ArtifactDownloadError:
                raise
            except OSError:
                raise ArtifactDownloadError(
                    f"Could not verify required model artifact '{filename}'."
                ) from None

        yield verified_dir
