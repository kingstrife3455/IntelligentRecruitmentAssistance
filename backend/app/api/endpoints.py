from fastapi import APIRouter, UploadFile, File, Form, BackgroundTasks, HTTPException
from typing import List, Dict, Any
from app.models.api_schemas import WorkflowInitiateRequest, ReviewRequest, CandidateResponse, ManagerReview, ChatRequest, ChatResponse
from app.graph.builder import graph, memory
from app.models.state import CandidateState
import uuid
import asyncio
from app.utils.pdf import parse_pdf
from app.core.chat_agent import ask_candidate_question

router = APIRouter()

# In-memory storage for demo purposes to map candidate_id to thread_id
# In production, this would be in a DB
THREAD_MAP = {}
ERROR_MAP = {}

def run_graph_background(thread_id: str, inputs: Dict[str, Any] = None, command: str = "invoke"):
    """
    Helper to run graph in background to avoid blocking API
    """
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        if command == "invoke":
            graph.invoke(inputs, config={**config, "recursion_limit": 50})
        elif command == "resume":
            # Corrected the syntax error from the user's provided snippet.
            # The original line already included "recursion_limit": 50.
            graph.invoke(None, config={**config, "recursion_limit": 50})
    except Exception as e:
        print(f"Error running graph for thread {thread_id}: {e}")
        ERROR_MAP[thread_id] = str(e)

@router.post("/workflow/start", response_model=CandidateResponse)
async def start_workflow(
    background_tasks: BackgroundTasks,
    job_description: str = Form(...),
    cv_file: UploadFile = File(...)
):
    # Parse CV based on content type
    if cv_file.content_type == "application/pdf" or cv_file.filename.endswith(".pdf"):
        from app.utils.pdf import parse_pdf
        cv_content = await parse_pdf(cv_file)
    else:
        # Fallback for text files
        content = await cv_file.read()
        cv_content = content.decode("utf-8")
    
    candidate_id = str(uuid.uuid4())
    thread_id = candidate_id # Using candidate_id as thread_id for simplicity
    
    THREAD_MAP[candidate_id] = thread_id
    
    initial_state = {
        "job_description": job_description,
        "cv_content": cv_content,
        "candidate_id": candidate_id,
        "anonymized_cv": None,
        "score": None,
        "is_shortlisted": False,
        "is_verified": False,
        "manager_feedback": None
    }
    
    # Run the graph in background
    background_tasks.add_task(run_graph_background, thread_id, initial_state, "invoke")
    
    return {
        "candidate_id": candidate_id,
        "status": "processing",
        "message": "Workflow started"
    }

@router.get("/candidate/{candidate_id}") #, response_model=CandidateResponse
async def get_candidate_status(candidate_id: str):
    thread_id = THREAD_MAP.get(candidate_id)
    if not thread_id:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        # Get current state snapshot
        state_snapshot = graph.get_state(config)
        current_values = state_snapshot.values
        next_steps = state_snapshot.next
        
        status = "processing"
        
        # Determine status based on graph state
        if not next_steps:
             # If no next steps, check if we are at END or just initialized?
             # If graph finished, next is empty tuple
             if current_values:
                 status = "completed"
             else:
                 status = "processing" # or failed
        elif "human_review" in next_steps: 
            # If next step is human_review (because we interrupted BEFORE it)
            status = "review"
        
        # Parse relevant data
        response = {
            "candidate_id": candidate_id,
            "status": status,
            "score": current_values.get("score"),
            "verification_status": "Verified" if current_values.get("is_verified") else "Unverified/Flagged",
            "report": current_values.get("final_report"),
            "is_shortlisted": current_values.get("is_shortlisted"),
            "jd_compliance": current_values.get("jd_compliance"),
            "is_flagged_security": current_values.get("is_flagged_security"),
            "security_reason": current_values.get("security_reason")
        }
        
        return response
        
    except Exception as e:
        print(f"Error fetching state: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/review")
async def review_candidate(request: ReviewRequest, background_tasks: BackgroundTasks):
    thread_id = THREAD_MAP.get(request.candidate_id)
    if not thread_id:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    config = {"configurable": {"thread_id": thread_id}}
    
    # Update State with manager decision
    # If approved -> Loop proceeds to END (implemented in check_manager_approval)
    # If rejected/revision -> loop proceeds to Coach
    
    feedback_text = request.feedback or "Approved"
    if request.approved:
        feedback_text = "Approved"
        
    graph.update_state(config, {"manager_feedback": feedback_text})
    
    # Resume graph execution
    # Since we interrupted BEFORE human_review, invoking now will run human_review node then proceed
    background_tasks.add_task(run_graph_background, thread_id, None, "resume")
    
    return {"status": "processing", "message": "Review submitted, resuming workflow"}

@router.post("/chat/{candidate_id}", response_model=ChatResponse)
async def ask_candidate_chat(candidate_id: str, request: ChatRequest):
    """
    Answers a question about a candidate based on their anonymized CV.
    """
    try:
        thread_id = THREAD_MAP.get(candidate_id)
        if not thread_id:
             raise HTTPException(status_code=404, detail="Candidate not found")
             
        config = {"configurable": {"thread_id": thread_id}}
        state_snapshot = graph.get_state(config)
        
        if not state_snapshot or not state_snapshot.values:
             raise HTTPException(status_code=404, detail="Candidate state not initialized")
             
        anonymized_cv = state_snapshot.values.get("anonymized_cv")
        if not anonymized_cv:
             raise HTTPException(status_code=400, detail="Anonymized CV not available for this candidate yet.")
             
        answer = ask_candidate_question(anonymized_cv, request.question)
        return ChatResponse(answer=answer)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Chat API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
