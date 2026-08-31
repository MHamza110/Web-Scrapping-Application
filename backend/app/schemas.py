from typing import Any, List
from pydantic import BaseModel, Field, field_validator

from .config import DEFAULT_LIMIT, MAX_LIMIT
from .security import validate_url


def _clamp_limit(value: int) -> int:
    if value < 1:
        return 1
    if value > MAX_LIMIT:
        return MAX_LIMIT
    return value


class SelectorsConfig(BaseModel):
    item: str
    title: str | None = None
    price: str | None = None
    availability: str | None = None
    rating: str | None = None
    url: str | None = None
    company: str | None = None
    location: str | None = None
    tags: str | None = None
    posted: str | None = None


class PreviewRequest(BaseModel):
    url: str
    selectors: SelectorsConfig | None = None

    @field_validator("url")
    @classmethod
    def _validate_url(cls, v: str) -> str:
        return validate_url(v)


class ScrapeRequest(BaseModel):
    url: str
    limit: int = DEFAULT_LIMIT
    selectors: SelectorsConfig | None = None

    @field_validator("url")
    @classmethod
    def _validate_url(cls, v: str) -> str:
        return validate_url(v)

    @field_validator("limit")
    @classmethod
    def _clamp_limit(cls, v: int) -> int:
        return _clamp_limit(v)


class PreviewResult(BaseModel):
    domain: str
    estimated_count: int
    fields: List[str]
    sample: List[dict]


class ScrapeResult(BaseModel):
    task_id: int
    type: str
    url: str
    domain: str
    count: int
    duration_seconds: float
    csv_filename: str
    data: List[dict]


class TaskOut(BaseModel):
    id: int
    type: str
    url: str
    domain: str
    csv_filename: str
    count: int
    limit: int
    duration_seconds: float
    created_at: Any


class ErrorResponse(BaseModel):
    detail: str


class ScholarshipRequest(BaseModel):
    url: str
    limit: int = DEFAULT_LIMIT
    selectors: SelectorsConfig | None = None
    keywords: str | None = None
    min_score: int = 1
    include_full_content: bool = True
    use_browser: bool = False

    @field_validator("url")
    @classmethod
    def _validate_url(cls, v: str) -> str:
        return validate_url(v)

    @field_validator("limit")
    @classmethod
    def _clamp_limit(cls, v: int) -> int:
        return _clamp_limit(v)
