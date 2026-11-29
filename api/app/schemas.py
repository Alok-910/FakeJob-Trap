"""Strict request and response schemas for the local prediction API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictStr


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    job_title: StrictStr | None = None
    company_profile: StrictStr | None = None
    job_description: StrictStr | None = None
    requirements: StrictStr | None = None
    benefits: StrictStr | None = None


class PredictionResponse(BaseModel):
    label: Literal[0, 1]
    prediction: Literal["potentially legitimate", "potentially fraudulent"]
    score: float = Field(ge=0.0, le=1.0)
    score_interpretation: Literal["uncalibrated sigmoid score; not a calibrated probability"]
    advisory_message: str
    model_identifier: str
    disclaimer: str


class HealthResponse(BaseModel):
    api_status: Literal["ok"]
    model_loaded: bool
    model_name: str
    device: str
