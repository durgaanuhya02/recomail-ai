import asyncio
import io
import csv
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from .csv_parser import parse_csv
from .llm_client import generate_email
from .models import (
    CustomerRow, GeneratedEmail, UploadResponse,
    GenerateRequest, GenerateResponse,
)
from .config import LLM_PROVIDER, OPENAI_API_KEY, GEMINI_API_KEY, GEMINI_MODEL, GROQ_API_KEY

PLACEHOLDERS = {"", "your_openai_api_key_here", "your_gemini_api_key_here",
                "get_your_free_key_from_aistudio.google.com"}

app = FastAPI(title="RecoMail AI", version="1.0.0")

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (replace with DB for production)
uploaded_customers: list[CustomerRow] = []
generated_emails: list[GeneratedEmail] = []


@app.on_event("startup")
async def validate_api_key():
    """Fail fast if the API key is missing or still a placeholder."""
    import logging
    logger = logging.getLogger("recomail")

    if LLM_PROVIDER == "gemini":
        key = GEMINI_API_KEY
        name = "GEMINI_API_KEY"
    elif LLM_PROVIDER == "groq":
        key = GROQ_API_KEY
        name = "GROQ_API_KEY"
    else:
        key = OPENAI_API_KEY
        name = "OPENAI_API_KEY"

    if not key or key.strip() in PLACEHOLDERS:
        raise RuntimeError(
            f"❌ {name} is not configured. "
            f"Open backend/.env and set a real API key, then restart the server."
        )

    logger.info(f"✅ Provider: {LLM_PROVIDER.upper()} | {name}: {key[:12]}...{key[-4:]}")


@app.get("/")
def root():
    return {"message": "RecoMail AI API is running"}


@app.get("/config")
def get_config():
    """Return active LLM provider so the frontend can display it."""
    return {"provider": LLM_PROVIDER, "model": GEMINI_MODEL if LLM_PROVIDER == "gemini" else "gpt-4o-mini"}


@app.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    """Accept CSV file, validate, and return preview."""
    global uploaded_customers

    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV files are allowed")

    content = await file.read()
    try:
        customers, response = parse_csv(content)
    except ValueError as e:
        raise HTTPException(400, str(e))

    uploaded_customers = customers
    return response


@app.post("/generate", response_model=GenerateResponse)
async def generate_emails(request: GenerateRequest):
    """Generate personalized emails for all uploaded customers."""
    global uploaded_customers, generated_emails

    if not uploaded_customers:
        raise HTTPException(400, "No customers uploaded. Please upload a CSV first.")

    # Always use the provider from .env — ignore any frontend override
    provider = LLM_PROVIDER

    # Process sequentially to respect free-tier rate limits
    results = []
    for customer in uploaded_customers:
        email = await generate_email(customer, provider)
        results.append(email)
    generated_emails = results
    succeeded = sum(1 for e in results if not e.error)
    failed = len(results) - succeeded

    return GenerateResponse(
        total=len(results),
        succeeded=succeeded,
        failed=failed,
        emails=results,
    )


@app.get("/download")
def download_csv():
    """Download generated emails as CSV."""
    if not generated_emails:
        raise HTTPException(400, "No emails generated yet")

    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=["customer_id", "email_address", "name", "segment", "subject", "body", "cta", "error"],
    )
    writer.writeheader()
    for email in generated_emails:
        writer.writerow(email.model_dump())

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=generated_emails.csv"},
    )
