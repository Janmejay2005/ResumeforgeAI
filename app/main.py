import io
import uuid
import logging
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Response, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.config import settings
from app.services.gemini_service import gemini_service
from app.services.pdf_service import pdf_service
from app.services.razorpay_service import razorpay_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("resumeforge")

app = FastAPI(
    title="ResumeForge AI",
    description="Gemini-Powered ATS Resume & Cover Letter Generator",
    version="1.0.0"
)

# CORS & Static mounting
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Temporary in-memory cache for generated documents & paid tokens
DOC_CACHE: Dict[str, Dict[str, Any]] = {}
DOWNLOAD_TOKEN_TTL = timedelta(minutes=15)
DOWNLOAD_TOKENS: Dict[str, Dict[str, Any]] = {}

class GenerateRequest(BaseModel):
    name: str = Field(..., example="Janmejay Kumar Singh")
    email: Optional[str] = Field(None, example="janmejay@example.com")
    phone: Optional[str] = Field(None, example="+91 98765 43210")
    college: str = Field(..., example="LNCT Bhopal")
    branch: str = Field(..., example="B.Tech Computer Science")
    year: str = Field(..., example="2026")
    role_type: str = Field("Tech", example="Tech")
    skills: str = Field(..., example="Python, FastAPI, JavaScript, SQL, Git")
    project1: Optional[str] = Field(None, example="College fest volunteer coordination")
    project2: Optional[str] = Field(None, example="Social media campaign for student club")
    internships: Optional[str] = Field(None, example="Software Intern at Tech Corp (2 mos)")
    achievements: Optional[str] = Field(None, example="Hackathon Winner 2025")
    job_description: str = Field(..., example="Looking for a Python Developer Intern proficient in REST APIs and SQL.")

class CreateOrderRequest(BaseModel):
    doc_id: str

class VerifyPaymentRequest(BaseModel):
    doc_id: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

class DownloadPDFRequest(BaseModel):
    doc_id: str
    download_token: Optional[str] = None

@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "razorpay_key_id": settings.RAZORPAY_KEY_ID or "rzp_test_demo12345",
            "price_inr": settings.RESUME_PRICE_INR,
            "download_mode": settings.download_mode_label
        }
    )

@app.post("/api/generate")
async def generate_resume_flow(req: GenerateRequest):
    """Executes full Gemini generation pipeline: Resume + Cover Letter + ATS Scoring."""
    try:
        student_data = req.dict()
        logger.info(f"Generating resume for candidate: {student_data.get('name')}")

        # 1. Generate ATS Resume Content
        resume_data = gemini_service.generate_resume(student_data)

        # 2. Generate Cover Letter
        cover_letter_data = gemini_service.generate_cover_letter(student_data, resume_data)

        # 3. Calculate Resume ATS Score & Tips
        score_data = gemini_service.score_resume(student_data, resume_data)

        # 4. Cache generated payload with unique Document ID
        doc_id = f"doc_{uuid.uuid4().hex[:12]}"
        DOC_CACHE[doc_id] = {
            "student_data": student_data,
            "resume_data": resume_data,
            "cover_letter_data": cover_letter_data,
            "score_data": score_data
        }

        return {
            "success": True,
            "doc_id": doc_id,
            "resume": resume_data,
            "cover_letter": cover_letter_data,
            "score": score_data
        }
    except Exception as e:
        logger.error(f"Error in generate endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/create-order")
async def create_payment_order(req: CreateOrderRequest):
    if req.doc_id not in DOC_CACHE:
        raise HTTPException(status_code=404, detail="Document session expired or not found.")

    try:
        order_resp = razorpay_service.create_order(amount_inr=settings.RESUME_PRICE_INR)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    # Bind the provider order to this document before returning it to the client.
    DOC_CACHE[req.doc_id]["order_id"] = order_resp["order_id"]
    DOC_CACHE[req.doc_id]["order_amount"] = order_resp["amount"]
    DOC_CACHE[req.doc_id]["order_currency"] = order_resp["currency"]
    return order_resp

@app.post("/api/create-free-download")
async def create_free_download(req: CreateOrderRequest):
    """Issue a short-lived, document-bound token for explicitly enabled free mode."""
    if not settings.free_downloads_enabled:
        raise HTTPException(status_code=403, detail="Free downloads are not enabled.")
    if req.doc_id not in DOC_CACHE:
        raise HTTPException(status_code=404, detail="Document session expired or not found.")
    download_token = secrets.token_urlsafe(32)
    token_digest = hashlib.sha256(download_token.encode()).hexdigest()
    DOWNLOAD_TOKENS[token_digest] = {
        "doc_id": req.doc_id,
        "expires_at": datetime.now(timezone.utc) + DOWNLOAD_TOKEN_TTL,
        "used": False,
    }
    return {"success": True, "download_token": download_token}

@app.post("/api/verify-payment")
async def verify_payment_order(req: VerifyPaymentRequest):
    if req.doc_id not in DOC_CACHE:
        raise HTTPException(status_code=404, detail="Document session expired.")

    doc_entry = DOC_CACHE[req.doc_id]
    if doc_entry.get("order_id") != req.razorpay_order_id:
        raise HTTPException(status_code=400, detail="Payment order is not valid for this document.")
    if doc_entry.get("paid"):
        raise HTTPException(status_code=409, detail="Payment has already been verified.")

    is_valid = razorpay_service.verify_payment(
        order_id=req.razorpay_order_id,
        payment_id=req.razorpay_payment_id,
        signature=req.razorpay_signature
    )

    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid payment signature.")

    # Store only a digest; the bearer token is bound to this document and expires.
    download_token = secrets.token_urlsafe(32)
    token_digest = hashlib.sha256(download_token.encode()).hexdigest()
    DOWNLOAD_TOKENS[token_digest] = {
        "doc_id": req.doc_id,
        "expires_at": datetime.now(timezone.utc) + DOWNLOAD_TOKEN_TTL,
        "used": False,
    }
    doc_entry["paid"] = True

    return {
        "success": True,
        "download_token": download_token,
        "message": "Payment verified successfully!"
    }

@app.get("/api/download-pdf/{doc_id}")
async def download_pdf_get(doc_id: str, token: Optional[str] = None):
    """Streams single-page PDF download for verified sessions."""
    if doc_id not in DOC_CACHE:
        raise HTTPException(status_code=404, detail="Document session expired.")

    doc_entry = DOC_CACHE[doc_id]

    if not token:
        raise HTTPException(status_code=403, detail="A valid download token is required.")
    token_digest = hashlib.sha256(token.encode()).hexdigest()
    token_entry = DOWNLOAD_TOKENS.get(token_digest)
    now = datetime.now(timezone.utc)
    if (not token_entry or token_entry["doc_id"] != doc_id or token_entry["used"]
            or token_entry["expires_at"] <= now):
        raise HTTPException(status_code=403, detail="Download token is invalid or expired.")
    token_entry["used"] = True

    pdf_bytes = pdf_service.generate_resume_pdf(
        resume_data=doc_entry["resume_data"],
        cover_letter_data=doc_entry.get("cover_letter_data")
    )

    candidate_name = doc_entry["resume_data"].get("name", "Candidate").replace(" ", "_")
    filename = f"{candidate_name}_ResumeForge_ATS.pdf"

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
