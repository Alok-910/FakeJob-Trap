"""FastAPI tests: mocked services for cases and one real-checkpoint integration."""

from __future__ import annotations

import sys
import unittest
from io import BytesIO
from pathlib import Path

from pypdf import PdfWriter

from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from api.app.config import Settings  # noqa: E402
from api.app.main import create_app  # noqa: E402
from api.app.middleware import PredictionBodyLimitMiddleware  # noqa: E402


class FakePredictionService:
    model_identifier = "fake-model-test"
    device_description = "test-device"

    def predict_text(self, text: str) -> dict[str, object]:
        joined = text.casefold()
        suspicious = "upfront fee" in joined or "send a deposit" in joined
        label = int(suspicious)
        return {
            "label": label,
            "prediction": "potentially fraudulent" if suspicious else "potentially legitimate",
            "score": 0.91 if suspicious else 0.12,
            "score_interpretation": "uncalibrated sigmoid score; not a calibrated probability",
            "advisory_message": "Test advisory only.",
            "model_identifier": self.model_identifier,
            "disclaimer": "Test disclaimer.",
        }


def fake_app() -> object:
    return create_app(
        Settings(models_dir=PROJECT_ROOT / "models"),
        service_loader=lambda _settings: FakePredictionService(),
    )


def pdf_with_text(text: str) -> bytes:
    """Build a tiny standards-shaped PDF fixture without external test files."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    result = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(result))
        result.extend(f"{number} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    xref_offset = len(result)
    result.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    result.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        result.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    result.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(result)


def encrypted_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.encrypt("correct-horse-battery")
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


class ApiEndpointTests(unittest.TestCase):
    def test_health_endpoint_reports_loaded_model(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "api_status": "ok",
                "model_loaded": True,
                "model_name": "fake-model-test",
                "device": "test-device",
            },
        )

    def test_readiness_endpoint_requires_loaded_model(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.get("/ready")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["model_loaded"])
        self.assertEqual(response.json()["device"], "test-device")

    def test_cors_allows_only_the_configured_origin(self) -> None:
        settings = Settings(
            models_dir=PROJECT_ROOT / "models",
            cors_origins=("https://frontend.example",),
        )
        app = create_app(settings, service_loader=lambda _settings: FakePredictionService())
        headers = {
            "Origin": "https://frontend.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        }
        with TestClient(app) as client:
            allowed = client.options("/predict", headers=headers)
            denied = client.options(
                "/predict",
                headers={**headers, "Origin": "https://untrusted.example"},
            )
        self.assertEqual(allowed.headers.get("access-control-allow-origin"), "https://frontend.example")
        self.assertNotIn("access-control-allow-origin", denied.headers)

    def test_legitimate_like_request_and_response_schema(self) -> None:
        payload = {
            "job_title": "Office Coordinator",
            "company_profile": "Northwind is a regional accounting company.",
            "job_description": "Coordinate interviews and maintain applicant records.",
            "requirements": "Two years of administrative experience.",
            "benefits": "Health coverage and paid leave.",
        }
        with TestClient(fake_app()) as client:
            response = client.post("/predict", json=payload)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["label"], 0)
        self.assertEqual(body["prediction"], "potentially legitimate")
        self.assertEqual(body["model_identifier"], "fake-model-test")
        self.assertEqual(
            set(body),
            {
                "label",
                "prediction",
                "score",
                "score_interpretation",
                "advisory_message",
                "model_identifier",
                "disclaimer",
            },
        )
        self.assertEqual(body["score"], 0.12)
        self.assertIn("uncalibrated", body["score_interpretation"])
        self.assertEqual(response.headers["cache-control"], "no-store")

    def test_suspicious_like_request_maps_to_fraud_label(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict",
                json={"job_description": "Pay an upfront fee to reserve the position."},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["label"], 1)
        self.assertEqual(response.json()["prediction"], "potentially fraudulent")

    def test_empty_or_whitespace_input_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post("/predict", json={"job_title": "  ", "benefits": "&nbsp;"})
        self.assertEqual(response.status_code, 422)
        self.assertIn("meaningful text", response.json()["detail"])

    def test_combined_input_over_character_limit_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post("/predict", json={"job_description": "x" * 20_001})
        self.assertEqual(response.status_code, 413)
        self.assertIn("20000-character", response.json()["detail"])

    def test_request_body_byte_limit_is_enforced(self) -> None:
        app = create_app(
            Settings(
                models_dir=PROJECT_ROOT / "models",
                max_input_characters=20_000,
                max_request_body_bytes=64,
            ),
            service_loader=lambda _settings: FakePredictionService(),
        )
        with TestClient(app) as client:
            response = client.post("/predict", json={"job_description": "a" * 100})
        self.assertEqual(response.status_code, 413)
        self.assertIn("byte limit", response.json()["detail"])

    def test_missing_request_body_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict", content=b"", headers={"content-type": "application/json"}
            )
        self.assertEqual(response.status_code, 422)
        self.assertIn("Invalid request body", response.json()["detail"])

    def test_malformed_json_is_rejected_without_echoing_payload(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict",
                content=b"{this is not json",
                headers={"content-type": "application/json"},
            )
        self.assertEqual(response.status_code, 422)
        self.assertIn("Invalid request body", response.json()["detail"])
        self.assertNotIn("this is not json", response.text)

    def test_model_loading_failure_degrades_health_and_disables_prediction(self) -> None:
        def failing_loader(_settings: Settings) -> object:
            raise FileNotFoundError("C:/private/path/bilstm_best.pt")

        app = create_app(
            Settings(models_dir=PROJECT_ROOT / "models"),
            service_loader=failing_loader,  # type: ignore[arg-type]
        )
        with TestClient(app) as client:
            health = client.get("/health")
            readiness = client.get("/ready")
            prediction = client.post("/predict", json={"job_description": "A valid job description."})
        self.assertEqual(health.status_code, 200)
        self.assertFalse(health.json()["model_loaded"])
        self.assertEqual(health.json()["device"], "unavailable")
        self.assertEqual(readiness.status_code, 503)
        self.assertFalse(readiness.json()["model_loaded"])
        self.assertEqual(prediction.status_code, 503)
        self.assertNotIn("private/path", prediction.text)

    def test_actual_checkpoint_integration_prediction(self) -> None:
        app = create_app(Settings(models_dir=PROJECT_ROOT / "models"))
        payload = {
            "job_title": "Operations Assistant",
            "company_profile": "A locally operated distribution business.",
            "job_description": (
                "Schedule deliveries, update inventory records, and respond to customer inquiries."
            ),
            "requirements": "Clear written communication and spreadsheet experience.",
            "benefits": "Paid training and annual leave.",
        }
        with TestClient(app) as client:
            health = client.get("/health")
            response = client.post("/predict", json=payload)
        self.assertEqual(health.status_code, 200)
        self.assertTrue(health.json()["model_loaded"])
        self.assertIn("RTX 4050", health.json()["device"])
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertIn(body["label"], (0, 1))
        self.assertGreaterEqual(body["score"], 0.0)
        self.assertLessEqual(body["score"], 1.0)
        self.assertIn("uncalibrated", body["score_interpretation"])
        self.assertEqual(body["model_identifier"], "fake-job-trap-bilstm-pytorch-epoch-7")

    def test_valid_txt_upload_uses_shared_prediction_service(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict/file",
                files={"file": ("job.txt", b"Office role coordinating schedules.", "text/plain")},
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["label"], 0)

    def test_valid_text_pdf_upload_extracts_job_description(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict/file",
                files={"file": ("job.pdf", pdf_with_text("Office role coordinating schedules."), "application/pdf")},
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["label"], 0)

    def test_pdf_validation_uses_content_not_mime_type_alone(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict/file",
                files={"file": ("job.pdf", pdf_with_text("Office role details."), "text/plain")},
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["label"], 0)

    def test_empty_upload_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post("/predict/file", files={"file": ("empty.txt", b"", "text/plain")})
        self.assertEqual(response.status_code, 422)
        self.assertIn("empty", response.json()["detail"])

    def test_upload_above_five_megabytes_is_rejected(self) -> None:
        payload = b"a" * ((5 * 1024 * 1024) + 1)
        with TestClient(fake_app()) as client:
            response = client.post("/predict/file", files={"file": ("large.txt", payload, "text/plain")})
        self.assertEqual(response.status_code, 413)
        self.assertIn("file limit", response.json()["detail"])

    def test_unsupported_upload_extension_returns_415(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post("/predict/file", files={"file": ("job.docx", b"not accepted", "application/octet-stream")})
        self.assertEqual(response.status_code, 415)
        self.assertIn(".txt and .pdf", response.json()["detail"])

    def test_corrupted_pdf_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post("/predict/file", files={"file": ("broken.pdf", b"%PDF-1.4\nnot a valid PDF", "application/pdf")})
        self.assertEqual(response.status_code, 422)
        self.assertIn("malformed", response.json()["detail"])

    def test_password_protected_pdf_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post("/predict/file", files={"file": ("locked.pdf", encrypted_pdf(), "application/pdf")})
        self.assertEqual(response.status_code, 422)
        self.assertIn("encrypted", response.json()["detail"])

    def test_pdf_without_extractable_text_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post("/predict/file", files={"file": ("blank.pdf", pdf_with_text(""), "application/pdf")})
        self.assertEqual(response.status_code, 422)
        self.assertIn("no extractable text", response.json()["detail"])

    def test_extracted_text_over_model_limit_is_rejected(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict/file",
                files={"file": ("long.txt", ("x" * 20_001).encode("utf-8"), "text/plain")},
            )
        self.assertEqual(response.status_code, 413)
        self.assertIn("20000-character", response.json()["detail"])

    def test_uploaded_pdf_with_wrong_extension_is_rejected_by_content_check(self) -> None:
        with TestClient(fake_app()) as client:
            response = client.post(
                "/predict/file",
                files={"file": ("misnamed.txt", pdf_with_text("A real PDF payload."), "text/plain")},
            )
        self.assertEqual(response.status_code, 415)
        self.assertIn("PDF", response.json()["detail"])

    def test_actual_checkpoint_integration_with_txt_and_pdf_uploads(self) -> None:
        app = create_app(Settings(models_dir=PROJECT_ROOT / "models"))
        text = (
            b"Operations Assistant. Schedule inventory and respond to customer inquiries. "
            b"Clear written communication and spreadsheet experience. Paid training and annual leave."
        )
        with TestClient(app) as client:
            health = client.get("/health")
            txt_response = client.post(
                "/predict/file", files={"file": ("posting.txt", text, "text/plain")}
            )
            pdf_response = client.post(
                "/predict/file",
                files={"file": ("posting.pdf", pdf_with_text(text.decode("ascii")), "application/pdf")},
            )
        self.assertTrue(health.json()["model_loaded"])
        self.assertIn("RTX 4050", health.json()["device"])
        for response in (txt_response, pdf_response):
            self.assertEqual(response.status_code, 200, response.text)
            body = response.json()
            self.assertIn(body["label"], (0, 1))
            self.assertIn("uncalibrated", body["score_interpretation"])
            self.assertEqual(body["model_identifier"], "fake-job-trap-bilstm-pytorch-epoch-7")
            self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(txt_response.json()["prediction"], pdf_response.json()["prediction"])


class UploadBodyMiddlewareTests(unittest.IsolatedAsyncioTestCase):
    async def test_streamed_upload_limit_works_without_content_length(self) -> None:
        sent: list[dict[str, object]] = []
        chunks = iter(
            [
                {"type": "http.request", "body": b"12345", "more_body": True},
                {"type": "http.request", "body": b"67890", "more_body": False},
            ]
        )

        async def receive() -> dict[str, object]:
            return next(chunks)

        async def send(message: dict[str, object]) -> None:
            sent.append(message)

        async def downstream(_scope: object, wrapped_receive: object, _send: object) -> None:
            await wrapped_receive()  # type: ignore[operator]
            await wrapped_receive()  # type: ignore[operator]

        middleware = PredictionBodyLimitMiddleware(
            downstream, max_bytes=64, max_upload_bytes=8  # type: ignore[arg-type]
        )
        scope = {
            "type": "http",
            "method": "POST",
            "path": "/predict/file",
            "headers": [(b"content-type", b"multipart/form-data; boundary=test")],
        }
        await middleware(scope, receive, send)
        self.assertEqual(sent[0]["status"], 413)
        self.assertIn(b"byte limit", sent[1]["body"])
        self.assertIn((b"cache-control", b"no-store"), sent[0]["headers"])


if __name__ == "__main__":
    unittest.main()
