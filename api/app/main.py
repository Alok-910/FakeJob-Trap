"""Local FastAPI application; defaults to no persistence and localhost use."""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.datastructures import UploadFile as StarletteUploadFile

from .config import Settings
from .middleware import PredictionBodyLimitMiddleware, RequestBodyTooLarge
from .schemas import HealthResponse, PredictionRequest, PredictionResponse
from .services.document_extractor import DocumentInputError, extract_job_text
from .services.model_service import (
    MODEL_NAME,
    EmptyAdvertisementError,
    ModelPredictionService,
    load_model_service,
)
from fake_job_trap.preprocessing import combine_text_fields


logger = logging.getLogger("fake_job_trap.api")
def create_app(
    settings: Settings | None = None,
    *,
    service_loader: Callable[[Settings], ModelPredictionService] = load_model_service,
) -> FastAPI:
    api_settings = settings or Settings.from_environment()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            app.state.prediction_service = service_loader(api_settings)
            app.state.model_load_error = None
        except Exception as exc:
            # Keep the service available for health reporting; never return the
            # internal path/exception text to callers and never log request text.
            app.state.prediction_service = None
            app.state.model_load_error = type(exc).__name__
            logger.error("Model startup failed (%s); prediction is disabled.", type(exc).__name__)
        yield

    application = FastAPI(
        title="FAKE JOB TRAP API",
        description="Local advisory screening API backed by a trained BiLSTM with TXT/PDF text uploads.",
        version="1.0.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(api_settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Accept", "Content-Type"],
    )
    application.add_middleware(
        PredictionBodyLimitMiddleware,
        max_bytes=api_settings.max_request_body_bytes,
        max_upload_bytes=api_settings.max_upload_body_bytes,
    )

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, _exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Invalid request body. Send a JSON object with string text fields."
            },
            headers={"Cache-Control": "no-store"},
        )

    @application.get("/health", response_model=HealthResponse)
    async def health(request: Request) -> HealthResponse:
        service = getattr(request.app.state, "prediction_service", None)
        return HealthResponse(
            api_status="ok",
            model_loaded=service is not None,
            model_name=service.model_identifier if service is not None else MODEL_NAME,
            device=service.device_description if service is not None else "unavailable",
        )

    @application.get("/ready")
    async def readiness(request: Request) -> JSONResponse:
        """Return a failing HTTP status until inference artifacts are loaded."""
        service = getattr(request.app.state, "prediction_service", None)
        if service is None:
            return JSONResponse(
                status_code=503,
                content={"status": "not_ready", "model_loaded": False},
                headers={"Cache-Control": "no-store"},
            )
        return JSONResponse(
            content={
                "status": "ready",
                "model_loaded": True,
                "model_name": service.model_identifier,
                "device": service.device_description,
            },
            headers={"Cache-Control": "no-store"},
        )

    @application.post("/predict", response_model=PredictionResponse)
    async def predict(
        payload: PredictionRequest, request: Request, response: Response
    ) -> PredictionResponse:
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
        service = getattr(request.app.state, "prediction_service", None)
        if service is None:
            raise HTTPException(
                status_code=503,
                detail="The model is unavailable. Check local model artifacts and restart the API.",
                headers={"Cache-Control": "no-store"},
            )

        fields = payload.model_dump()
        return _predict_fields(fields, service, api_settings.max_input_characters)

    @application.post(
        "/predict/file",
        response_model=PredictionResponse,
        openapi_extra={
            "requestBody": {
                "required": True,
                "content": {
                    "multipart/form-data": {
                        "schema": {
                            "type": "object",
                            "required": ["file"],
                            "properties": {
                                "file": {"type": "string", "format": "binary"}
                            },
                        }
                    }
                },
            }
        },
    )
    async def predict_file(request: Request, response: Response) -> PredictionResponse:
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
        service = getattr(request.app.state, "prediction_service", None)
        if service is None:
            raise HTTPException(
                status_code=503,
                detail="The model is unavailable. Check local model artifacts and restart the API.",
                headers={"Cache-Control": "no-store"},
            )
        if not request.headers.get("content-type", "").lower().startswith("multipart/form-data"):
            raise HTTPException(status_code=415, detail="Upload one .txt or .pdf file as multipart form data.")

        try:
            form = await request.form(max_files=1, max_fields=0)
        except RequestBodyTooLarge:
            # Let the outer body-limit middleware turn streamed overages into 413.
            raise
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail="The multipart upload is malformed. Choose one .txt or .pdf file and retry.",
            ) from exc
        try:
            if set(form.keys()) != {"file"}:
                raise HTTPException(status_code=422, detail="Upload exactly one file in the 'file' field.")
            uploaded = form.get("file")
            if not isinstance(uploaded, StarletteUploadFile) or not uploaded.filename:
                raise HTTPException(status_code=422, detail="Upload one file with a .txt or .pdf filename.")
            content = await uploaded.read(api_settings.max_upload_file_bytes + 1)
            filename = uploaded.filename
        finally:
            await form.close()

        if len(content) > api_settings.max_upload_file_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"The uploaded file exceeds the {api_settings.max_upload_file_bytes // (1024 * 1024)} MB file limit.",
            )
        try:
            extracted_text = await asyncio.to_thread(
                extract_job_text,
                filename,
                content,
                max_characters=api_settings.max_input_characters,
            )
        except DocumentInputError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

        # The upload is the description field; reuse the same field combiner,
        # model service, tokenizer, normalization, and prediction semantics.
        return _predict_fields(
            {
                "job_title": None,
                "company_profile": None,
                "job_description": extracted_text,
                "requirements": None,
                "benefits": None,
            },
            service,
            api_settings.max_input_characters,
        )

    return application


def _predict_fields(
    fields: dict[str, str | None],
    service: ModelPredictionService,
    max_characters: int,
) -> PredictionResponse:
    """Use the established training-time field order and shared inference path."""
    combined_character_count = sum(len(value) for value in fields.values() if value is not None)
    if combined_character_count > max_characters:
        raise HTTPException(
            status_code=413,
            detail=f"Combined input exceeds the {max_characters}-character limit.",
            headers={"Cache-Control": "no-store"},
        )
    combined_text = combine_text_fields(
        {
            "title": fields.get("job_title"),
            "company_profile": fields.get("company_profile"),
            "description": fields.get("job_description"),
            "requirements": fields.get("requirements"),
            "benefits": fields.get("benefits"),
        }
    )
    if not combined_text:
        raise HTTPException(
            status_code=422,
            detail="At least one field must contain meaningful text.",
            headers={"Cache-Control": "no-store"},
        )
    try:
        return PredictionResponse(**service.predict_text(combined_text))
    except EmptyAdvertisementError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Prediction failed (%s).", type(exc).__name__)
        raise HTTPException(
            status_code=500,
            detail="Prediction could not be completed. Please try again.",
            headers={"Cache-Control": "no-store"},
        ) from exc


app = create_app()
