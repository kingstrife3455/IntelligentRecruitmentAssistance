from app.models.state import CandidateState
from typing import Dict

def compiler_node(state: CandidateState) -> Dict:
    """
    Compiles all data into a final report for the manager.
    """
    print("---COMPILER---")
    
    is_flagged_security = state.get("is_flagged_security", False)
    if is_flagged_security:
        security_reason = state.get("security_reason", "Unknown security risk.")
        return {"final_report": f"⚠️ SECURITY ALERT: PROCESSING HALTED\n\nReason: {security_reason}\n\nThis candidate's submission contains patterns indicative of prompt injection or malicious intent. The system has blocked further processing to protect integrity."}

    score = state.get("score", 0)
    is_shortlisted = state.get("is_shortlisted", False)
    verification = state.get("verification_result", {})
    is_verified = state.get("is_verified", False)
    questions = state.get("interview_questions", [])
    anonymized_cv = state.get("anonymized_cv", "N/A")
    feedback = state.get("feedback", "No feedback.")
    
    # Simple text report generation
    # Format verification details
    verification_details = verification.get("details", [])
    
    if not is_shortlisted:
        details_str = "Verification skipped because the candidate was not shortlisted (Score < 50%)."
        is_verified = False # Ensure status is FLAGGED or SKIPPED conceptually
    elif not verification_details:
        details_str = verification.get("message", "No verification details available.")
    else:
        details_str = ""
        for item in verification_details:
            company_name = item.get('company')
            reason = item.get('reason', '')
            if item.get("exists"):
                details_str += f"\n    - The company '{company_name}' was found online. {reason}"
            else:
                details_str += f"\n    - We could not find an online presence for '{company_name}'. {reason}"

    jd_compliance = state.get("jd_compliance", {})
    compliance_issues = jd_compliance.get("issues", [])
    
    compliance_section = ""
    if not jd_compliance.get("compliant", True) and compliance_issues:
        compliance_section = "\n    ⚠️ JOB DESCRIPTION COMPLIANCE WARNINGS:\n"
        for issue in compliance_issues:
            compliance_section += f"    - {issue}\n"
    
    
    report = f"""{compliance_section}
    CANDIDATE EVALUATION REPORT
    ---------------------------
    Shortlisted: {'YES' if is_shortlisted else 'NO'}
    Score: {score}/100
    
    Feedback:
    {feedback}
    
    Verification Status: {'VERIFIED' if is_verified else 'FLAGGED'}
    Employment Verification Details: {details_str}
    
    Proposed Interview Questions:
    """
    
    for i, q in enumerate(questions, 1):
        report += f"{i}. {q}\n"
        
    return {"final_report": report}
