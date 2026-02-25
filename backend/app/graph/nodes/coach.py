from app.models.state import CandidateState
from app.rag.tech_retriever import get_tech_retriever
from app.core.llm import get_kimi_reasoning
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from typing import Dict, List

def coach_node(state: CandidateState) -> Dict:
    """
    Generates technical interview questions using RAG.
    """
    print("---INTERVIEW COACH---")
    
    # If not verified, we might skip or generate generic questions?
    # The flow says: If verified -> Coach. If not -> Compiler (fraud flag).
    # So this node assumes we are here because we passed verification (or are in the happy path).
    
    job_description = state["job_description"]
    
    # Retrieve Technical Knowledge
    retriever = get_tech_retriever()
    docs = retriever.invoke(job_description) # Use JD to find relevant tech stacks
    context = "\n\n".join([d.page_content for d in docs])
    
    llm = get_kimi_reasoning()
    parser = JsonOutputParser()
    
    manager_feedback = state.get("manager_feedback", "")
    existing_questions = state.get("interview_questions", []) or []

    if manager_feedback and existing_questions:
        prompt = ChatPromptTemplate.from_template(
            """You are a Technical Interview Coach.
            The manager has requested a revision with the following feedback: "{manager_feedback}"
            
            We already have these questions:
            {existing_questions}
            
            Based on the Job Description and the Company's Technical Knowledge Base, generate 2 NEW, ADDITIONAL interview questions that specifically address the manager's feedback.
            Do not duplicate existing questions.
            
            Job Description:
            {job_description}
            
            Company Technical Knowledge:
            {context}
            
            Format each question strictly as:
            [Category Name] Question text...
            
            Start with the Category in square brackets. Do NOT use markdown bolding (i.e., do not use **).
            
            Output JSON:
            {{
                "new_questions": ["New Question 1", "New Question 2"]
            }}
            """
        )
        try:
            # Ensure existing_questions is a list of strings
            existing_questions_str = "\n".join([str(q) for q in existing_questions])
            
            result = (prompt | llm | parser).invoke({
                "job_description": job_description, 
                "context": context,
                "manager_feedback": manager_feedback,
                "existing_questions": existing_questions_str
            })
            new_questions = result.get("new_questions", [])
            final_questions = existing_questions + new_questions
        except Exception as e:
            print(f"Error in Coach (Revision): {e}")
            final_questions = existing_questions
    else:
        # Initial Generation (10 questions)
        prompt = ChatPromptTemplate.from_template(
            """You are a Technical Interview Coach.
            Based on the Job Description and the Company's proprietary Technical Knowledge Base, generate a list of specific interview questions across these categories - Skillsets required by the job description, questions to verify the candidate's work experience and relevant problem solving skills or behavioral questions related to the job description, technical questions tailored to our internal tech stack.
            
            Job Description:
            {job_description}
            
            Company Technical Knowledge:
            {context}
            
            Generate 10 questions across the categories evenly.
            
            Format each question strictly as:
            [Category Name] Question text...
            
            Start with the Category in square brackets. Do NOT use markdown bolding (i.e., do not use **).
            
            Output JSON:
            {{
                "interview_questions": ["Question 1", "Question 2", ...]
            }}
            """
        )
        try:
            result = (prompt | llm | parser).invoke({
                "job_description": job_description, 
                "context": context
            })
            final_questions = result.get("interview_questions", [])
        except Exception as e:
            print(f"Error in Coach (Initial): {e}")
            final_questions = ["Describe your experience with Python.", "Tell me about a time you failed."]

    return {"interview_questions": final_questions}
