from app.models.state import CandidateState
from app.core.llm import get_gemini_flash
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from typing import Dict

def screener_node(state: CandidateState) -> Dict:
    """
    Evaluates the anonymized CV against the Job Description.
    """
    print("---CV SCREENER---")
    job_description = state["job_description"]
    anonymized_cv = state.get("anonymized_cv", "")

    # Fast-fail if CV content is missing or indicates an error
    if not anonymized_cv or anonymized_cv.startswith("ERROR:"):
        return {
            "score": 0.0,
            "feedback": f"Failed to process CV: {anonymized_cv or 'Empty content'}. Please upload a text-readable PDF (not a scan).",
            "is_shortlisted": False
        }
    
    llm = get_gemini_flash()
    
    parser = JsonOutputParser()
    
    prompt = ChatPromptTemplate.from_template(
        """You are an expert Technical Recruiter.
        Evaluate the following anonymized CV against the Job Description.
        
        Job Description:
        {job_description}
        
        Candidate CV:
        {anonymized_cv}
        
        Score the candidate from 0 to 100 based on skill match, experience, and relevance.
        Provide a brief feedback summary.
        The summary should also include the candidate's weakness against the job description.
        Determine if they should be shortlisted (Score >= 50).
        
        Output JSON:
        {{
            "score": float,
            "feedback": "string",
            "is_shortlisted": boolean
        }}
        """
    )
    
    chain = prompt | llm | parser
    
    try:
        result = chain.invoke({"job_description": job_description, "anonymized_cv": anonymized_cv})
    except Exception as e:
        print(f"Error in Screener: {e}")
        # Improve error message capture
        result = {"score": 0.0, "feedback": f"Error during AI analysis: {str(e)}", "is_shortlisted": False}
        
    return {
        "score": result.get("score", 0),
        "feedback": result.get("feedback", ""),
        "is_shortlisted": result.get("is_shortlisted", False)
    }
