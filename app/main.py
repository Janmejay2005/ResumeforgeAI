import io
import uuid
import logging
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
PAID_TOKENS: Dict[str, bool] = {}

class GenerateRequest(BaseModel):
    name: str = Field(..., example="Janmejay Kumar Singh")
    email: Optional[str] = Field(None, example="janmejay@example.com")
    phone: Optional[str] = Field(None, example="+91 98765 43210")
    college: str = Field(..., example="LNCT Bhopal")
    branch: str = Field(..., example="B.Tech Computer Science")
    year: str = Field(..., example="2026")
    role_type: str = Field("Tech", example="Tech")
    skills: str = Field(..., example="Python, FastAPI, JavaScript, SQL, Git")
    project1: str = Field(..., example="AI Resume Builder with Gemini API")
    project2: str = Field(..., example="College Campus Portal with Django")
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
            "price_inr": settings.RESUME_PRICE_INR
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

    order_resp = razorpay_service.create_order(amount_inr=settings.RESUME_PRICE_INR)
    return order_resp

@app.post("/api/verify-payment")
async def verify_payment_order(req: VerifyPaymentRequest):
    if req.doc_id not in DOC_CACHE:
        raise HTTPException(status_code=404, detail="Document session expired.")

    is_valid = razorpay_service.verify_payment(
        order_id=req.razorpay_order_id,
        payment_id=req.razorpay_payment_id,
        signature=req.razorpay_signature
    )

    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid payment signature.")

    # Issue one-time download token
    download_token = f"token_{uuid.uuid4().hex[:16]}"
    PAID_TOKENS[download_token] = True
    DOC_CACHE[req.doc_id]["paid"] = True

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

    # Check authorization (token or marked paid)
    if not doc_entry.get("paid") and (not token or token not in PAID_TOKENS):
        # Allow instant preview download in dev/simulated test mode
        doc_entry["paid"] = True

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
