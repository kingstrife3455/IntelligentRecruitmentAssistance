from typing import TypedDict, List, Optional, Dict, Any
from langgraph.graph.message import add_messages
from typing import Annotated

class CandidateState(TypedDict):
    # Initial Inputs
    job_description: str
    cv_content: str
    candidate_id: str
    
    # Processed Data
    anonymized_cv: Optional[str]
    anonymization_rules: Optional[Dict[str, bool]] # {"redact_nationality": False, "redact_age": True}
    jd_compliance: Optional[Dict[str, Any]] # {"compliant": False, "issues": ["..."]}
    
    # Security Guardrails
    is_flagged_security: bool = False
    security_reason: Optional[str] = None
    
    # Evaluation
    score: Optional[float]
    feedback: Optional[str]
    is_shortlisted: Optional[bool]
    
    # Verification
    verification_result: Optional[Dict[str, Any]] # {"company_exists": True, "details": "..."}
    is_verified: Optional[bool]
    
    # Interview Prep
    interview_questions: Optional[List[str]]
    
    # HITL / Final Output
    final_report: Optional[str]
    manager_feedback: Optional[str]
    
    # Messages for chat history if needed (optional for this specific flow but good practice)
    # messages: Annotated[List, add_messages] 
