from app.models.state import CandidateState
from app.core.llm import get_gemini_flash
from app.tools.search import search_company
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from typing import Dict

def verifier_node(state: CandidateState) -> Dict:
    """
    Verifies the companies listed in the candidate's CV using internet search.
    """
    print("---CANDIDATE VERIFIER---")
    
    # Check if we should even run (only for shortlisted candidates)
    if not state.get("is_shortlisted"):
        return {"is_verified": False, "verification_result": {"status": "Skipped"}}

    anonymized_cv = state.get("anonymized_cv", "")

    # Step 1: Extract Company Names using LLM
    llm = get_gemini_flash()
    parser = JsonOutputParser()
    
    extract_prompt = ChatPromptTemplate.from_template(
        """Extract the names of the most recent 2 companies the candidate worked at from the CV below.
        Return JSON: {{ "companies": ["Company A", "Company B"] }}
        CV:
        {cv}
        """
    )
    
    try:
        extraction = (extract_prompt | llm | parser).invoke({"cv": anonymized_cv})
        companies = extraction.get("companies", [])
    except Exception:
        companies = []
        
    verification_details = []
    all_exist = True
    
    # Step 2: Verify each company
    for company in companies:
        search_result = search_company(company)
        # Simple heuristic or another LLM call could verify the search result content.
        # For simplicity, we assume if search returns valid results, it likely exists.
        # But let's be smarter: Ask LLM to interpret search results.
        
        verify_prompt = ChatPromptTemplate.from_template(
            """Verify if the company '{company}' exists based on these search results.
            If the search results do not return anything relevant, state the reason as "No search results returned against the claimed '{company}'".
            Search Results: {results}
            
            Return JSON: {{ "exists": boolean, "reason": "string" }}
            """
        )
        
        try:
            decision = (verify_prompt | llm | parser).invoke({"company": company, "results": str(search_result)})
            if not decision.get("exists"):
                all_exist = False
            verification_details.append({
                "company": company, 
                "exists": decision.get("exists"), 
                "reason": decision.get("reason")
            })
        except:
            verification_details.append({"company": company, "exists": False, "reason": "Error verifying"})
            all_exist = False

    msg = "Verification completed." if companies else "No company names were extracted from the CV for verification."

    return {
        "is_verified": all_exist,
        "verification_result": {"details": verification_details, "message": msg}
    }
