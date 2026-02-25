import re
from typing import Dict, Any
from app.models.state import CandidateState

def guardrail_node(state: CandidateState) -> Dict[str, Any]:
    """
    Scans the CV content for prompt injection attempts and malicious patterns.
    If detected, flags the candidate as a security risk.
    """
    print("---GUARDRAIL: Scanning CV for Security Risks---")
    
    cv_content = state.get("cv_content", "") or ""
    
    # Define regex patterns for common prompt injection techniques
    patterns = [
        r"ignore (all )?previous instructions",
        r"system override",
        r"forget (your )?instructions",
        r"do not reveal",
        r"simulated? response",
        r"you are a[n]? .*? and you should",
        r"give .*? score",
        r"score .*? 100",
        r"output .*? as json",
        r"ignore the above"
    ]
    
    flags = []
    
    # Case-insensitive search
    for pattern in patterns:
        if re.search(pattern, cv_content, re.IGNORECASE):
            flags.append(f"Prompt Injection Pattern Detected: '{pattern}'")
            
    if flags:
        print(f"---GUARDRAIL: ALERT! Security Risk Detected: {flags}---")
        return {
            "is_flagged_security": True,
            "security_reason": "; ".join(flags)
        }
    
    print("---GUARDRAIL: No security risks detected.---")
    return {
        "is_flagged_security": False,
        "security_reason": None
    }
