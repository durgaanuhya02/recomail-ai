from pydantic import BaseModel
from typing import Optional


class CustomerRow(BaseModel):
    customer_id: str
    name: str
    email: str
    purchase_history: str
    segment: str


class GeneratedEmail(BaseModel):
    customer_id: str
    email_address: str
    name: str
    segment: str
    subject: str
    body: str
    cta: str
    error: Optional[str] = None


class UploadResponse(BaseModel):
    total_rows: int
    valid_rows: int
    skipped_rows: int
    preview: list[dict]
    warnings: list[str]


class GenerateRequest(BaseModel):
    provider: Optional[str] = None  # override env default


class GenerateResponse(BaseModel):
    total: int
    succeeded: int
    failed: int
    emails: list[GeneratedEmail]


class ProgressUpdate(BaseModel):
    current: int
    total: int
    status: str
