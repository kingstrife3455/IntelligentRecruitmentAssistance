from app.models.state import CandidateState
from app.rag.hr_retriever import get_hr_retriever
from app.core.llm import get_kimi_reasoning, get_gemini_flash
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from typing import Dict
import traceback

def job_analyzer_node(state: CandidateState) -> Dict:
    """
    Analyzes the Job Description against HR guidelines to determine anonymization rules.
    """
    print("---JOB ANALYZER---")
    job_description = state["job_description"]
    
    # Retrieve HR Guidelines
    retriever = get_hr_retriever()
    docs = retriever.invoke(job_description)
    context = "\n\n".join([d.page_content for d in docs])
    
    # We will use Kimi to extract structured info from the JD
    llm = get_kimi_reasoning()
    
    parser = JsonOutputParser()
    
    prompt = ChatPromptTemplate.from_template(
        """You are an expert HR Policy compliance agent. 
        Your task is two-fold:
        1. Analyze the Job Description and the provided Company HR Guidelines to determine which information MUST be anonymized in the candidate's CV.
        2. Audit the Job Description itself for any violations of the HR Guidelines (e.g., bias, discrimination, non-compliant terms).
        
        Strictly follow these rules for Anonymization:
        1. Always redact 'name', 'email', 'phone', 'address' (PII).
        2. Check Guidelines for 'nationality' or 'age'. Redact if normally required, unless this specific role has a documented exception in the guidelines.
        3. 'gender', 'race', 'religion' must ALWAYS be redacted.
        
        Strictly follow these rules for JD Compliance Audit:
        1. Check for broken rules in the HR Guidelines (e.g., specifying age ranges like '25-35', gender preferences like 'male', or family status like 'single').
        2. If violations are found, set 'compliant' to False and list the specific issues.
        
        HR Guidelines:
        {context}
        
        Job Description:
        {job_description}
        
        Output a JSON object:
        {{
            "anonymization_rules": {{
                "redact_nationality": boolean,
                "redact_age": boolean,
                "redact_gender": true,
                "redact_race": true,
                "redact_religion": true
            }},
            "jd_compliance": {{
                "compliant": boolean,
                "issues": ["Issue 1", "Issue 2"]
            }}
        }}
        """
    )
    
    chain = prompt | llm | parser
    
    try:
        result = chain.invoke({"context": context, "job_description": job_description})
        rules = result.get("anonymization_rules", {})
        compliance = result.get("jd_compliance", {"compliant": True, "issues": []})
        
        # Log compliance issues if any
        if not compliance.get("compliant"):
            print(f"---JD COMPLIANCE WARNING: {compliance.get('issues')}---")
            
    except Exception as e:
        print(f"Error in Job Analyzer with primary LLM: {e}")
        print(f"Full traceback:\n{traceback.format_exc()}")
        print("Retrying Job Analyzer with Gemini Flash fallback...")
        try:
            fallback_llm = get_gemini_flash()
            fallback_chain = prompt | fallback_llm | parser
            result = fallback_chain.invoke({"context": context, "job_description": job_description})
            rules = result.get("anonymization_rules", {})
            compliance = result.get("jd_compliance", {"compliant": True, "issues": []})
            if not compliance.get("compliant"):
                print(f"---JD COMPLIANCE WARNING (fallback): {compliance.get('issues')}---")
        except Exception as fallback_e:
            print(f"Fallback LLM also failed: {fallback_e}")
            # Last resort: strict redaction, mark compliance as unknown
            rules = {
                "redact_nationality": True,
                "redact_age": True,
                "redact_gender": True,
                "redact_race": True,
                "redact_religion": True
            }
            compliance = {"compliant": False, "issues": ["Compliance check failed — manual review required."]}
        
    return {
        "anonymization_rules": rules,
        "jd_compliance": compliance
    }
