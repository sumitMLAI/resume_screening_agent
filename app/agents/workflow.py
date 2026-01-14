"""
LangGraph Workflow for HR Resume Screening
Defines the workflow graph with nodes and edges
"""

import sys
import os

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from typing import Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.agents.langgraph_state import HRAgentState
from app.agents.nodes import (
    skill_matching_node,
    experience_scoring_node,
    project_relevance_node,
    bias_detection_node,
    aggregate_results_node,
    should_continue_after_bias,
    reject_candidate_node,
)


def build_workflow() -> StateGraph:
    """
    Build the HR Resume Screening workflow graph.
    
    Workflow:
    1. Start -> Parallel execution of skill, experience, project, bias agents
    2. After all agents complete -> Check bias
    3. If bias detected -> Reject
    4. If no bias -> Aggregate results -> End
    
    Returns:
        Compiled StateGraph workflow
    """
    # Create the graph with state type
    workflow = StateGraph(HRAgentState)
    
    # Add nodes
    workflow.add_node("skill_matching", skill_matching_node)
    workflow.add_node("experience_scoring", experience_scoring_node)
    workflow.add_node("project_relevance", project_relevance_node)
    workflow.add_node("bias_detection", bias_detection_node)
    workflow.add_node("aggregate_results", aggregate_results_node)
    workflow.add_node("reject_candidate", reject_candidate_node)
    
    # Set entry point
    workflow.set_entry_point("skill_matching")
    workflow.set_entry_point("experience_scoring")
    workflow.set_entry_point("project_relevance")
    workflow.set_entry_point("bias_detection")
    
    # Add edges from parallel agents to bias check
    # After skill_matching -> check bias
    workflow.add_edge("skill_matching", "bias_detection")
    
    # After experience_scoring -> check bias
    workflow.add_edge("experience_scoring", "bias_detection")
    
    # After project_relevance -> check bias
    workflow.add_edge("project_relevance", "bias_detection")
    
    # After bias_detection -> conditional routing
    workflow.add_conditional_edges(
        "bias_detection",
        should_continue_after_bias,
        {
            "aggregate": "aggregate_results",
            "reject": "reject_candidate",
        }
    )
    
    # After aggregate_results -> END
    workflow.add_edge("aggregate_results", END)
    
    # After reject_candidate -> END
    workflow.add_edge("reject_candidate", END)
    
    return workflow


def compile_workflow(checkpointer: Optional[MemorySaver] = None):
    """
    Compile the workflow with optional checkpointer.
    
    Args:
        checkpointer: Optional MemorySaver for state persistence
        
    Returns:
        Compiled workflow graph
    """
    workflow = build_workflow()
    
    if checkpointer:
        return workflow.compile(checkpointer=checkpointer)
    
    return workflow.compile()


def create_workflow_with_checkpointer():
    """
    Create workflow with in-memory checkpointer for debugging/checkpoints.
    
    Returns:
        Compiled workflow with MemorySaver
    """
    memory = MemorySaver()
    return compile_workflow(checkpointer=memory)


# Convenience function for running the workflow
def run_screening_workflow(
    job_description: str,
    resume_text: str,
    thread_id: Optional[str] = None
):
    """
    Run the HR screening workflow.
    
    Args:
        job_description: The job requirements
        resume_text: The candidate's resume
        thread_id: Optional thread ID for checkpointing
        
    Returns:
        Final state after workflow completion
    """
    from app.agents.langgraph_state import create_initial_state
    
    # Create initial state
    initial_state = create_initial_state(job_description, resume_text)
    
    # Compile workflow
    app = compile_workflow()
    
    # Configure thread if provided
    config = {"thread_id": thread_id} if thread_id else {}
    
    # Run workflow
    final_state = app.invoke(initial_state, config=config)
    
    return final_state


# For visualization/debugging
def get_workflow_graph():
    """
    Get the workflow graph for visualization.
    
    Returns:
        Uncompiled StateGraph for inspection
    """
    return build_workflow()


if __name__ == "__main__":
    # Example usage and graph visualization
    import json
    
    print("Building HR Screening Workflow...")
    workflow = build_workflow()
    
    # Try to print graph structure
    try:
        graph = compile_workflow()
        print("Workflow compiled successfully!")
        print("\nGraph nodes:", list(graph.nodes.keys()))
    except Exception as e:
        print(f"Error compiling workflow: {e}")
    
    # Show workflow structure
    print("\nWorkflow Structure:")
    print("Entry: skill_matching, experience_scoring, project_relevance, bias_detection (parallel)")
    print("Edges:")
    print("  skill_matching -> bias_detection")
    print("  experience_scoring -> bias_detection")
    print("  project_relevance -> bias_detection")
    print("  bias_detection -> (conditional)")
    print("    - aggregate: aggregate_results -> END")
    print("    - reject: reject_candidate -> END")

