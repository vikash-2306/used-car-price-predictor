"""Pydantic request/response models for the Used Car Price Predictor API."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class CarInput(BaseModel):
    """Validated car features for price prediction."""

    brand: str = Field(..., description="Car brand (e.g., Maruti Suzuki)")
    year: int = Field(..., ge=1990, le=2025, description="Manufacturing year")
    km_driven: float = Field(..., ge=0, description="Kilometers driven")
    fuel: Literal["Petrol", "Diesel", "CNG", "LPG", "Electric"] = Field(
        ..., description="Fuel type"
    )
    transmission: Literal["Manual", "Automatic"] = Field(
        ..., description="Transmission type"
    )
    owner: Literal["First", "Second", "Third", "Fourth & Above"] = Field(
        ..., description="Owner category"
    )
    engine_cc: float = Field(..., gt=0, description="Engine capacity in CC")

    @field_validator("brand")
    @classmethod
    def brand_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("brand must not be empty")
        return v.strip()


class PredictionResponse(BaseModel):
    """Prediction response with price and model version."""

    predicted_price_inr: float = Field(..., ge=0, description="Estimated price in INR")
    model_version: str = Field(..., description="Model version used for prediction")


class MetadataResponse(BaseModel):
    """Metadata endpoint response with dropdown options."""

    brands: list[str]
    fuels: list[str]
    transmissions: list[str]
    owners: list[str]
