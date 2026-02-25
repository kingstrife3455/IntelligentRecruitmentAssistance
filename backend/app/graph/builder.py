from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.models.state import CandidateState
from app.core.config import settings

# Import Nodes
from app.graph.nodes.job_analyzer import job_analyzer_node
from app.graph.nodes.guardrail import guardrail_node
from app.graph.nodes.anonymizer import anonymizer_node
from app.graph.nodes.screener import screener_node
from app.graph.nodes.verifier import verifier_node
from app.graph.nodes.coach import coach_node
from app.graph.nodes.compiler import compiler_node

# Define Conditionals
def check_shortlist(state: CandidateState):
    if state.get("is_shortlisted", False):
        return "verifier"
    return "compiler"

def check_verification(state: CandidateState):
    if state.get("is_verified", False):
        return "coach"
    return "compiler"

def check_manager_approval(state: CandidateState):
    feedback = state.get("manager_feedback", "")
    
    # If rejected, stop the workflow
    if feedback == "Rejected":
        return END
        
    # If explicit feedback exists and it's not "Approved", loop back
    if feedback and feedback.lower() != "approved":
        return "coach"
    return END

def check_security_flag(state: CandidateState):
    if state.get("is_flagged_security", False):
        return "compiler"
    return "anonymizer"

def human_review_node(state: CandidateState):
    # This node doesn't do much processing, it just exists to be the interruption point specific state update
    print("---MANAGER REVIEW---")
    return {} # State is updated via the resume payload

# Build Graph
builder = StateGraph(CandidateState)

# Add Nodes
builder.add_node("job_analyzer", job_analyzer_node)
builder.add_node("guardrail", guardrail_node)
builder.add_node("anonymizer", anonymizer_node)
builder.add_node("screener", screener_node)
builder.add_node("verifier", verifier_node)
builder.add_node("coach", coach_node)
builder.add_node("compiler", compiler_node)
builder.add_node("human_review", human_review_node)

# Set Entry Point
builder.set_entry_point("job_analyzer")

# Add Edges
builder.add_edge("job_analyzer", "guardrail")

# Conditional: Guardrail -> Anonymizer OR Compiler (Security Risk)
builder.add_conditional_edges(
    "guardrail",
    check_security_flag,
    {"anonymizer": "anonymizer", "compiler": "compiler"}
)

builder.add_edge("anonymizer", "screener")

# Conditional: Screener -> Verifier OR Compiler
builder.add_conditional_edges(
    "screener",
    check_shortlist,
    {"verifier": "verifier", "compiler": "compiler"}
)

# Verifier -> Coach (Always generate questions for shortlisted candidates)
builder.add_edge("verifier", "coach")

builder.add_edge("coach", "compiler")
builder.add_edge("compiler", "human_review")

# Conditional: Human Review -> END OR Coach (Loop back)
builder.add_conditional_edges(
    "human_review",
    check_manager_approval,
    {"coach": "coach", END: END}
)

# Persistence
memory = MemorySaver()

# Compile
# We interrupt *before* human_review to allow input?
# Actually prompt says: "After the Compiler formats the data, LangGraph triggers an interrupt()"
# And "The manager reviews... If Revision Needed... loop backwards".
# If we interrupt BEFORE human_review, the state is paused.
# When we resume, we provide the `manager_feedback` update.
# Then `human_review` node runs (maybe empty), then `check_manager_approval` runs.
graph = builder.compile(checkpointer=memory, interrupt_before=["human_review"])
