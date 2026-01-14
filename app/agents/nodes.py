"""
LangGraph Agent Nodes for HR Resume Screening
Defines node functions for each agent in the LangGraph workflow
"""

import sys
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from typing import Dict, Any, Optional
from langgraph.types import Command

from app.config.templates import (
    SKILL_MATCHING_PROMPT,
    EXPERIENCE_SCORING_PROMPT,
    PROJECT_RELEVANCE_PROMPT,
    BIAS_DETECTION_PROMPT,
)
from app.llm.grok_client import GroqClient, get_groq_client
from app.schemas.hr_request import (
    SkillMatchingResult,
    ExperienceScoringResult,
    ProjectRelevanceResult,
    BiasDetectionResult,
    RelevantProject,
)
from app.agents.langgraph_state import HRAgentState


# =====================
# Node Functions
# =====================

def skill_matching_node(state: HRAgentState) -> HRAgentState:
    """
    Node for skill matching analysis.
    
    Args:
        state: Current state with job_description and resume_text
        
    Returns:
        Updated state with skill matching results
    """
    logger.info("=" * 60)
    logger.info("[NODE CALL] skill_matching_node - Starting")
    logger.info("=" * 60)
    
    groq_client = get_groq_client()
    prompt_template = SKILL_MATCHING_PROMPT
    
    # Build prompt
    prompt = prompt_template.format(
        job_description=state.get("job_description", ""),
        resume=state.get("resume_text", "")
    )
    
    logger.info("[NODE PROCESS] Calling Groq API for skill matching...")
    
    # Call LLM
    response = groq_client.call_llm(prompt)
    
    logger.info("[NODE PROCESS] Received response from Groq API")
    
    # Parse JSON response
    try:
        result_dict = groq_client.parse_json_response(response)
        logger.info("[NODE PROCESS] Parsed skill matching results successfully")
    except Exception as e:
        logger.error(f"[NODE ERROR] Failed to parse skill matching response: {e}")
        # Fallback: return empty result on parse failure
        return {
            "matched_skills": [],
            "missing_skills": [],
            "skill_match_score": 0.0,
            "skill_results": SkillMatchingResult(
                matched_skills=[],
                missing_skills=[],
                skill_match_score=0.0
            ).model_dump(),
        }
    
    matched_skills = result_dict.get("matched_skills", [])
    missing_skills = result_dict.get("missing_skills", [])
    skill_match_score = float(result_dict.get("skill_match_score", 0.0))
    
    logger.info(f"[NODE RESULT] Matched Skills: {matched_skills}")
    logger.info(f"[NODE RESULT] Missing Skills: {missing_skills}")
    logger.info(f"[NODE RESULT] Skill Match Score: {skill_match_score:.2f}")
    logger.info("[NODE COMPLETE] skill_matching_node - Finished")
    
    # Create result object
    skill_results = SkillMatchingResult(
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        skill_match_score=skill_match_score
    )
    
    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_match_score": skill_match_score,
        "skill_results": skill_results.model_dump(),
    }


def experience_scoring_node(state: HRAgentState) -> HRAgentState:
    """
    Node for experience scoring analysis.
    
    Args:
        state: Current state with job_description and resume_text
        
    Returns:
        Updated state with experience scoring results
    """
    logger.info("=" * 60)
    logger.info("[NODE CALL] experience_scoring_node - Starting")
    logger.info("=" * 60)
    
    groq_client = get_groq_client()
    prompt_template = EXPERIENCE_SCORING_PROMPT
    
    # Build prompt
    prompt = prompt_template.format(
        job_description=state.get("job_description", ""),
        resume=state.get("resume_text", "")
    )
    
    logger.info("[NODE PROCESS] Calling Groq API for experience scoring...")
    
    # Call LLM
    response = groq_client.call_llm(prompt)
    
    logger.info("[NODE PROCESS] Received response from Groq API")
    
    # Parse JSON response
    try:
        result_dict = groq_client.parse_json_response(response)
        logger.info("[NODE PROCESS] Parsed experience scoring results successfully")
    except Exception as e:
        logger.error(f"[NODE ERROR] Failed to parse experience scoring response: {e}")
        # Fallback: return empty result on parse failure
        return {
            "years_of_experience": 0.0,
            "domain_relevance": "Low",
            "experience_score": 0.0,
            "experience_results": ExperienceScoringResult(
                years_of_experience=0.0,
                domain_relevance="Low",
                experience_score=0.0
            ).model_dump(),
        }
    
    years_of_experience = float(result_dict.get("years_of_experience", 0.0))
    domain_relevance = result_dict.get("domain_relevance", "Low")
    experience_score = float(result_dict.get("experience_score", 0.0))
    
    logger.info(f"[NODE RESULT] Years of Experience: {years_of_experience:.1f}")
    logger.info(f"[NODE RESULT] Domain Relevance: {domain_relevance}")
    logger.info(f"[NODE RESULT] Experience Score: {experience_score:.2f}")
    logger.info("[NODE COMPLETE] experience_scoring_node - Finished")
    
    # Create result object
    experience_results = ExperienceScoringResult(
        years_of_experience=years_of_experience,
        domain_relevance=domain_relevance,
        experience_score=experience_score
    )
    
    return {
        "years_of_experience": years_of_experience,
        "domain_relevance": domain_relevance,
        "experience_score": experience_score,
        "experience_results": experience_results.model_dump(),
    }


def project_relevance_node(state: HRAgentState) -> HRAgentState:
    """
    Node for project relevance analysis.
    
    Args:
        state: Current state with job_description, resume_text, and optional skill_results
        
    Returns:
        Updated state with project relevance results
    """
    logger.info("=" * 60)
    logger.info("[NODE CALL] project_relevance_node - Starting")
    logger.info("=" * 60)
    
    groq_client = get_groq_client()
    prompt_template = PROJECT_RELEVANCE_PROMPT
    
    # Get skill results if available
    skill_results = state.get("skill_results")
    if isinstance(skill_results, dict):
        skill_results_json = str(skill_results)
    else:
        skill_results_json = str(state.get("skill_results", {}))
    
    # Build prompt
    prompt = prompt_template.format(
        job_description=state.get("job_description", ""),
        resume=state.get("resume_text", ""),
        skill_results=skill_results_json
    )
    
    logger.info("[NODE PROCESS] Calling Groq API for project relevance...")
    
    # Call LLM
    response = groq_client.call_llm(prompt)
    
    logger.info("[NODE PROCESS] Received response from Groq API")
    
    # Parse JSON response
    try:
        result_dict = groq_client.parse_json_response(response)
        logger.info("[NODE PROCESS] Parsed project relevance results successfully")
    except Exception as e:
        logger.error(f"[NODE ERROR] Failed to parse project relevance response: {e}")
        # Fallback: Calculate a reasonable score based on skill match score
        skill_match_score = state.get("skill_match_score", 0.5)
        # If skill match is good, assume the candidate has relevant projects
        # Use a formula that gives at least 0.4 when skills are matched
        fallback_project_score = max(0.4, skill_match_score * 0.7)
        fallback_impact_level = "Medium" if skill_match_score >= 0.6 else "Low"
        logger.info(f"[NODE FALLBACK] Using skill-based fallback: score={fallback_project_score:.2f}, impact={fallback_impact_level}")
        return {
            "relevant_projects": [],
            "project_score": fallback_project_score,
            "impact_level": fallback_impact_level,
            "project_results": ProjectRelevanceResult(
                relevant_projects=[],
                project_score=fallback_project_score,
                impact_level=fallback_impact_level
            ).model_dump(),
        }
    
    # Parse projects
    relevant_projects = []
    for project in result_dict.get("relevant_projects", []):
        relevant_projects.append({
            "name": project.get("name", ""),
            "description": project.get("description", ""),
            "skills_demonstrated": project.get("skills_demonstrated", [])
        })
    
    project_score = float(result_dict.get("project_score", 0.0))
    impact_level = result_dict.get("impact_level", "Low")
    
    # Ensure minimum score if projects are found
    if len(relevant_projects) > 0 and project_score < 0.3:
        logger.warning(f"[NODE WARNING] Low project score ({project_score:.2f}) with {len(relevant_projects)} projects found. Adjusting to minimum 0.3")
        project_score = 0.3
    
    logger.info(f"[NODE RESULT] Relevant Projects Count: {len(relevant_projects)}")
    logger.info(f"[NODE RESULT] Project Score: {project_score:.2f}")
    logger.info(f"[NODE RESULT] Impact Level: {impact_level}")
    logger.info("[NODE COMPLETE] project_relevance_node - Finished")
    
    # Create result object
    project_results = ProjectRelevanceResult(
        relevant_projects=[
            RelevantProject(**p) for p in relevant_projects
        ],
        project_score=project_score,
        impact_level=impact_level
    )
    
    return {
        "relevant_projects": relevant_projects,
        "project_score": project_score,
        "impact_level": impact_level,
        "project_results": project_results.model_dump(),
    }


def bias_detection_node(state: HRAgentState) -> HRAgentState:
    """
    Node for bias detection analysis.
    
    Args:
        state: Current state with resume_text
        
    Returns:
        Updated state with bias detection results
    """
    logger.info("=" * 60)
    logger.info("[NODE CALL] bias_detection_node - Starting")
    logger.info("=" * 60)
    
    groq_client = get_groq_client()
    prompt_template = BIAS_DETECTION_PROMPT
    
    # Build prompt
    prompt = prompt_template.format(resume=state.get("resume_text", ""))
    
    logger.info("[NODE PROCESS] Calling Groq API for bias detection...")
    
    # Call LLM
    response = groq_client.call_llm(prompt)
    
    logger.info("[NODE PROCESS] Received response from Groq API")
    
    # Parse JSON response
    try:
        result_dict = groq_client.parse_json_response(response)
        logger.info("[NODE PROCESS] Parsed bias detection results successfully")
    except Exception as e:
        logger.error(f"[NODE ERROR] Failed to parse bias detection response: {e}")
        # Fallback: assume no bias on parse failure
        return {
            "bias_detected": False,
            "bias_notes": "",
            "bias_results": BiasDetectionResult(
                bias_detected=False,
                bias_notes=""
            ).model_dump(),
        }
    
    bias_detected = result_dict.get("bias_detected", False)
    bias_notes = result_dict.get("bias_notes", "")
    
    logger.info(f"[NODE RESULT] Bias Detected: {bias_detected}")
    logger.info(f"[NODE RESULT] Bias Notes: {bias_notes}")
    logger.info("[NODE COMPLETE] bias_detection_node - Finished")
    
    # Create result object
    bias_results = BiasDetectionResult(
        bias_detected=bias_detected,
        bias_notes=bias_notes
    )
    
    return {
        "bias_detected": bias_detected,
        "bias_notes": bias_notes,
        "bias_results": bias_results.model_dump(),
    }


def aggregate_results_node(state: HRAgentState) -> HRAgentState:
    """
    Node for aggregating all agent results and making final decision.
    
    Args:
        state: Current state with all agent results
        
    Returns:
        Updated state with final_score, decision, and reasoning
    """
    logger.info("=" * 60)
    logger.info("[NODE CALL] aggregate_results_node - Starting")
    logger.info("=" * 60)
    
    from app.agents.langgraph_state import aggregate_results
    
    logger.info("[NODE PROCESS] Aggregating results from all child agents...")
    
    result = aggregate_results(state)
    
    logger.info(f"[NODE RESULT] Final Score: {result.get('final_score', 0.0)}")
    logger.info(f"[NODE RESULT] Shortlist: {result.get('shortlist', False)}")
    logger.info(f"[NODE RESULT] Decision: {result.get('decision', 'Reject')}")
    logger.info(f"[NODE RESULT] Reasoning: {result.get('reasoning', [])}")
    logger.info("[NODE COMPLETE] aggregate_results_node - Finished")
    
    return result


def should_continue_after_bias(state: HRAgentState) -> str:
    """
    Determine whether to continue to aggregation or reject due to bias.
    
    Args:
        state: Current state with bias detection results
        
    Returns:
        "aggregate" if no bias, "reject" if bias detected
    """
    bias_detected = state.get("bias_detected", False) or False
    
    logger.info(f"[ROUTING] Bias check - Bias Detected: {bias_detected}")
    
    if bias_detected:
        logger.info("[ROUTING] Route: reject (bias detected)")
        return "reject"
    logger.info("[ROUTING] Route: aggregate (no bias)")
    return "aggregate"


def reject_candidate_node(state: HRAgentState) -> HRAgentState:
    """
    Node for rejecting candidate due to bias.
    
    Args:
        state: Current state with bias detection results
        
    Returns:
        Updated state with rejection decision
    """
    logger.info("=" * 60)
    logger.info("[NODE CALL] reject_candidate_node - Starting")
    logger.info("=" * 60)
    
    bias_notes = state.get("bias_notes", "")
    
    logger.info(f"[NODE RESULT] Bias Notes: {bias_notes}")
    logger.info("[NODE RESULT] Decision: Reject (bias detected)")
    logger.info("[NODE COMPLETE] reject_candidate_node - Finished")
    
    return {
        "final_score": 0.0,
        "shortlist": False,
        "decision": "Reject",
        "reasoning": ["Bias detected - cannot proceed with hiring consideration", 
                     f"Bias Note: {bias_notes}" if bias_notes else ""],
    }

