"""Tests for optional, checksum-pinned private model artifact loading."""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from api.app.config import Settings  # noqa: E402
from api.app.services.artifact_downloader import (
    ArtifactDownloadError,
    temporary_verified_artifacts,
)
from api.app.services.model_service import load_model_service


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def remote_settings(contents: dict[str, bytes] | None = None) -> Settings:
    files = contents or {
        "bilstm_best.pt": b"checkpoint contents",
        "vocabulary.json": b'{"vocab": 1}',
        "model_config.json": b'{"sequence_length": 4}',
    }
    return Settings(
        hf_token="private-test-token",
        hf_model_repo="owner/private-model",
        hf_model_revision="a" * 40,
        hf_checkpoint_sha256=digest(files["bilstm_best.pt"]),
        hf_vocabulary_sha256=digest(files["vocabulary.json"]),
        hf_model_config_sha256=digest(files["model_config.json"]),
    )


class ArtifactDownloaderTests(unittest.TestCase):
    def test_downloads_only_required_files_at_pinned_revision_and_cleans_temp_files(self) -> None:
        contents = {
            "bilstm_best.pt": b"checkpoint contents",
            "vocabulary.json": b'{"vocab": 1}',
            "model_config.json": b'{"sequence_length": 4}',
        }
        settings = remote_settings(contents)
        calls: list[dict[str, object]] = []
        temporary = tempfile.TemporaryDirectory()
        source_dir = Path(temporary.name)
        sources = {name: source_dir / name for name in contents}
        for name, content in contents.items():
            sources[name].write_bytes(content)

        def fake_download(**kwargs: object) -> str:
            calls.append(kwargs)
            return str(sources[str(kwargs["filename"])])

        with temporary_verified_artifacts(settings, downloader=fake_download) as models_dir:
            copied = {path.name: path.read_bytes() for path in models_dir.iterdir()}
            remote_temp_path = models_dir

        self.assertEqual(copied, contents)
        self.assertEqual(
            {str(call["filename"]) for call in calls},
            {"bilstm_best.pt", "vocabulary.json", "model_config.json"},
        )
        self.assertEqual(len(calls), 3)
        for call in calls:
            self.assertEqual(call["repo_id"], settings.hf_model_repo)
            self.assertEqual(call["revision"], settings.hf_model_revision)
            self.assertEqual(call["token"], settings.hf_token)
        self.assertFalse(remote_temp_path.exists())
        self.assertNotIn("private-test-token", repr(settings))
        temporary.cleanup()

    def test_checksum_mismatch_rejects_artifact_and_cleans_temporary_directory(self) -> None:
        settings = remote_settings()
        settings = Settings(
            **{
                **settings.__dict__,
                "hf_checkpoint_sha256": "0" * 64,
            }
        )
        with tempfile.TemporaryDirectory() as source_root:
            sources = {
                "bilstm_best.pt": Path(source_root) / "bilstm_best.pt",
                "vocabulary.json": Path(source_root) / "vocabulary.json",
                "model_config.json": Path(source_root) / "model_config.json",
            }
            for path in sources.values():
                path.write_bytes(b"untrusted content")

            with self.assertRaisesRegex(ArtifactDownloadError, "SHA-256 verification failed"):
                with temporary_verified_artifacts(
                    settings,
                    downloader=lambda **kwargs: str(sources[str(kwargs["filename"])]),
                ) as downloaded_dir:
                    self.fail(f"Unverified artifacts were yielded from {downloaded_dir}")

    def test_download_failure_message_does_not_include_token_or_remote_exception(self) -> None:
        settings = remote_settings()

        def failed_download(**_kwargs: object) -> str:
            raise RuntimeError("request failed with private-test-token")

        with self.assertRaises(ArtifactDownloadError) as caught:
            with temporary_verified_artifacts(settings, downloader=failed_download):
                pass
        self.assertNotIn(settings.hf_token, str(caught.exception))
        self.assertNotIn("request failed", str(caught.exception))

    def test_partial_environment_configuration_becomes_a_safe_startup_error(self) -> None:
        with patch.dict(os.environ, {"HF_TOKEN": "do-not-display"}, clear=True):
            settings = Settings.from_environment()
        self.assertIn("incomplete", settings.hf_artifact_config_error or "")
        self.assertNotIn("do-not-display", repr(settings))

    def test_non_commit_revision_is_rejected_by_environment_configuration(self) -> None:
        values = {
            "HF_TOKEN": "secret",
            "HF_MODEL_REPO": "owner/private-model",
            "HF_MODEL_REVISION": "main",
            "HF_MODEL_SHA256_CHECKPOINT": "a" * 64,
            "HF_MODEL_SHA256_VOCABULARY": "b" * 64,
            "HF_MODEL_SHA256_CONFIG": "c" * 64,
        }
        with patch.dict(os.environ, values, clear=True):
            settings = Settings.from_environment()
        self.assertIn("40-character commit", settings.hf_artifact_config_error or "")

    def test_local_mode_remains_the_default_when_hugging_face_is_unconfigured(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.from_environment()
        self.assertIsNone(settings.hf_token)
        self.assertIsNone(settings.hf_artifact_config_error)
        self.assertEqual(settings.models_dir, Settings.models_dir)

    def test_invalid_remote_configuration_fails_loader_without_exposing_details(self) -> None:
        settings = Settings(hf_artifact_config_error="Private model artifact configuration is incomplete.")
        with self.assertRaises(ArtifactDownloadError) as caught:
            load_model_service(settings)
        self.assertNotIn("token", str(caught.exception).casefold())


if __name__ == "__main__":
    unittest.main()
