"""Base Pydantic models for the application."""

from pydantic import BaseModel, ConfigDict


class BaseResponseModel(BaseModel):
    """Base model for API responses."""

    model_config = ConfigDict(
        from_attributes=True,
        validate_assignment=True,
    )


class ExampleModel(BaseResponseModel):
    """Example model demonstrating Pydantic V2 features."""

    name: str
    value: int
    description: str | None = None
