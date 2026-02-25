from app.models.state import CandidateState
from app.core.llm import get_gemini_flash
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import Dict, List

def anonymizer_node(state: CandidateState) -> Dict:
    """
    Deterministically strips PII from the CV based on the analysis rules using an LLM.
    """
    print("---CV ANONYMIZER---")
    cv_content = state["cv_content"]
    rules = state.get("anonymization_rules", {})
    
    # Base entities to redact
    redact_instructions = ["Name (PERSON)", "Email Address (EMAIL_ADDRESS)", "Phone Number (PHONE_NUMBER)", "Location/Address (LOCATION)", "National ID / Social Security Numbers"]
    
    if rules.get("redact_nationality", True):
        redact_instructions.append("Nationality (NRP)")
    if rules.get("redact_age", True):
        redact_instructions.append("Age/Date of Birth")
    if rules.get("redact_gender", True):
        redact_instructions.append("Gender")
    if rules.get("redact_race", True):
        redact_instructions.append("Race/Ethnicity")
    if rules.get("redact_religion", True):
        redact_instructions.append("Religion")
        
    redact_list_str = "\n".join([f"- {item}" for item in redact_instructions])
    
    llm = get_gemini_flash()
    parser = StrOutputParser()
    
    prompt = ChatPromptTemplate.from_template(
        """You are a strict data privacy and anonymization engine.
        Your task is to take the provided Candidate CV and replace specific pieces of Personal Identifiable Information (PII) with the tag <REDACTED>.
        
        You MUST redact the following types of information:
        {redact_list_str}
        
        CRITICAL RULES:
        1. Read through the entire CV carefully. If a name (like 'Sarah Lee') appears multiple times, redact EVERY instance of it.
        2. Replace the identified text with <REDACTED>. Do NOT simply delete the line, preserve the structure as much as possible.
        3. Do NOT change any other content or formatting in the CV, specifically work experience, skills, and education details.
        4. Return ONLY the fully redacted CV text. Do not add any conversational filler or introductory text.
        
        Original Candidate CV:
        {cv_content}
        """
    )
    
    try:
        chain = prompt | llm | parser
        anonymized_result = chain.invoke({
            "redact_list_str": redact_list_str,
            "cv_content": cv_content
        })
    except Exception as e:
        print(f"Error in Anonymizer Node: {e}")
        # IF LLM fails, we return an error state string to trigger the fast-fail in screener
        anonymized_result = "ERROR: Failed to anonymize CV content due to internal processing error."
    
    return {"anonymized_cv": anonymized_result}

