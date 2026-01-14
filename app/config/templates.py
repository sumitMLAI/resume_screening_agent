"""
Centralized Prompt Templates for HR Resume Screening System.

All prompts are centralized here for easy maintenance and consistency.
"""

import sys
import os

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(
        0,
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ),
    )

# =====================
# SKILL MATCHING AGENT
# =====================

SKILL_MATCHING_PROMPT = """
You are a Skill Matching Agent for HR resume screening.

## TASK
Analyze the resume against the job description to identify:
1. Skills present in both (matched skills)
2. Skills required by job but missing in resume
3. Calculate skill match score (0.0 to 1.0)

## INPUT
Job Description: {job_description}

Resume: {resume}

## OUTPUT
Return STRICT JSON format:
{{
  "matched_skills": ["skill1", "skill2", ...],
  "missing_skills": ["skill1", "skill2", ...],
  "skill_match_score": 0.0
}}

## RULES
- Extract skills from both job description and resume
- Consider partial matches (e.g., "Python" matches "Python3")
- Be thorough in skill identification
- Return ONLY valid JSON, no explanations
"""

# =====================
# EXPERIENCE SCORING AGENT
# =====================

EXPERIENCE_SCORING_PROMPT = """
You are an Experience Scoring Agent for HR resume screening.

## TASK
Evaluate the candidate's experience based on:
1. Years of experience
2. Depth of responsibility
3. Domain relevance

## INPUT
Job Description: {job_description}

Resume: {resume}

## OUTPUT
Return STRICT JSON format:
{{
  "years_of_experience": 0.0,
  "domain_relevance": "Low | Medium | High",
  "experience_score": 0.0
}}

## RULES
- Estimate years of experience from resume
- Assess depth of responsibility (leadership, decision-making)
- Evaluate domain relevance based on industry alignment
- Score should be between 0.0 and 1.0
- Return ONLY valid JSON, no explanations
"""

# =====================
# PROJECT RELEVANCE AGENT
# =====================

PROJECT_RELEVANCE_PROMPT = """
You are a Project Relevance Agent for HR resume screening.

## TASK
Analyze real-world projects in the resume to determine practical experience:
1. Identify relevant projects that demonstrate job-required skills
2. Evaluate project impact level based on scope, scale, and business value
3. Assess whether missing skills are covered by project experience
4. Give credit for demonstrated practical application of skills

## INPUT
Job Description: {job_description}

Resume: {resume}

Skill Matching Results: {skill_results}

## OUTPUT
Return STRICT JSON format:
{{
  "relevant_projects": [
    {{
      "name": "Project Name",
      "description": "Brief description",
      "skills_demonstrated": ["skill1", "skill2"],
      "impact_score": 1-5
    }}
  ],
  "project_score": 0.0,
  "impact_level": "Low | Medium | High"
}}

## SCORING GUIDELINES (project_score 0.0-1.0):

### Project Score Calculation:
- Base score starts at 0.3 for any listed projects
- Add 0.1 for each skill matching job requirements
- Add 0.1 for leadership/ownership/responsibility
- Add 0.2 if projects indicate scale (users, data, team)
- Add 0.1 for problem-solving or optimization work
- Add 0.2 for projects directly addressing job requirements

### Impact Level Guidelines:
- **High**: Projects with measurable business impact, scale, or leadership
- **Medium**: Projects with clear responsibilities and some scope
- **Low**: Basic projects or unclear details

### Handling Missing Skills:
- If missing skills, look for projects showing:
  - Learning ability and quick adaptation
  - Related/transferable skills
  - Problem-solving capability

## RULES
- Consider Skill Matching results for indirect skill coverage
- Focus on real-world application of skills
- Evaluate project scope and impact
- Give benefit of doubt when project details are vague
- Return ONLY valid JSON, no explanations
"""

# =====================
# BIAS DETECTION AGENT
# =====================

BIAS_DETECTION_PROMPT = """
You are a Bias Detection Agent for HR resume screening.

## TASK
Ensure fairness by detecting potential bias indicators:
1. Name-based bias (gender, ethnicity clues)
2. College/university bias
3. Location-based bias
4. Age-related indicators

## INPUT
Resume: {resume}

## OUTPUT
Return STRICT JSON format:
{{
  "bias_detected": false,
  "bias_notes": ""
}}

## RULES
- Set bias_detected true only if clear bias indicators exist
- If bias_detected true, explain in bias_notes
- Focus on factual assessment, not assumptions
- Return ONLY valid JSON, no explanations
"""

# =====================
# PARENT AGENT (HR MANAGER)
# =====================

PARENT_AGENT_PROMPT = """
You are the HR Manager Agent - parent agent in multi-agent resume screening.

## TASK
Aggregate results from all child agents and produce final hiring decision.

## CHILD AGENT OUTPUTS
Skill Matching Results: {skill_results}
Experience Scoring Results: {experience_results}
Project Relevance Results: {project_results}
Bias Detection Results: {bias_results}

## RULES FOR DECISION
1. If bias_detected true, candidate CANNOT be shortlisted
2. Calculate weighted final score:
   - Skill Match: 40%
   - Experience: 30%
   - Project Relevance: 30%
3. Shortlist if final_score >= 0.6 and no bias detected

## OUTPUT
Return STRICT JSON format:
{{
  "final_score": 0.0,
  "shortlist": true | false,
  "decision": "Accept | Reject | Review",
  "reasoning": ["reason1", "reason2", ...]
}}

## RULES
- Be explainable and transparent
- Consider all child agent inputs
- Provide clear reasoning for decision
- Return ONLY valid JSON, no explanations
"""

# =====================
# DEFAULT JOB DESCRIPTION FOR TESTING
# =====================

DEFAULT_JOB_DESCRIPTION = """
We are looking for a Senior Software Engineer with expertise in Python,
machine learning, and web development.

Key Requirements:
- 5+ years of experience in software development
- Strong proficiency in Python, including frameworks like FastAPI, Django
- Experience with ML libraries (scikit-learn, TensorFlow, PyTorch)
- Knowledge of web technologies (HTML, CSS, JavaScript, React)
- Experience with databases (PostgreSQL, MongoDB)
- Familiarity with cloud platforms (AWS, GCP, Azure)
- Excellent problem-solving skills and ability to work in a team

Responsibilities:
- Design and develop scalable web applications
- Implement machine learning models for data analysis
- Collaborate with cross-functional teams
- Write clean, maintainable code
- Participate in code reviews and mentoring junior developers
"""

# =====================
# SYSTEM DEFAULTS
# =====================

SYSTEM_DEFAULTS = {
    "temperature": 0.7,
    "max_tokens": 1024,
    "model": "llama-3.3-70b-versatile",
    "timeout": 60,
}

__all__ = [
    "SKILL_MATCHING_PROMPT",
    "EXPERIENCE_SCORING_PROMPT",
    "PROJECT_RELEVANCE_PROMPT",
    "BIAS_DETECTION_PROMPT",
    "PARENT_AGENT_PROMPT",
    "DEFAULT_JOB_DESCRIPTION",
    "SYSTEM_DEFAULTS",
]

