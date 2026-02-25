from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class JobDescriptionUpload(BaseModel):
    content: str
    
class CVUpload(BaseModel):
    content: str
    filename: str

class WorkflowInitiateRequest(BaseModel):
    job_description: str
    cv_content: str

class ReviewRequest(BaseModel):
    candidate_id: str
    approved: bool
    feedback: Optional[str] = None

class CandidateResponse(BaseModel):
    candidate_id: str
    status: str # processing, completed, failed, review
    message: Optional[str] = None
    score: Optional[float] = None
    verification_status: Optional[str] = None
    report: Optional[str] = None
    is_shortlisted: Optional[bool] = None
    jd_compliance: Optional[Dict[str, Any]] = None
    is_flagged_security: Optional[bool] = None
    security_reason: Optional[str] = None

class ManagerReview(BaseModel):
    is_approved: bool
    feedback: Optional[str] = None

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
