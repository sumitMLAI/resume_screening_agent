"""
HR Screening API Routes.

FastAPI endpoints for HR resume screening with user history tracking.
"""

import sys
from typing import Any, Dict, Optional

from fastapi import APIRouter, File, Header, HTTPException, UploadFile, status
from PyPDF2 import PdfReader

from app.agents.parent_agent import ParentAgent
from app.config.templates import DEFAULT_JOB_DESCRIPTION
from app.llm.grok_client import get_groq_client, reset_groq_client
from app.schemas.hr_request import HRScreeningRequest, HRScreeningResponse
from app.schemas.user import ScreeningHistoryResponse
from app.services.auth_service import get_auth_service
from app.services.history_service import get_history_service
from app.utils.auth import decode_token

# Add parent directory to path for direct execution
if __name__ == "__main__":
    sys.path.insert(
        0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )


router = APIRouter(prefix="/api/hr", tags=["HR Screening"])

# Global parent agent instance
_parent_agent: Optional[ParentAgent] = None


def extract_text_from_pdf(file: UploadFile) -> str:
    """Extract text from an uploaded PDF file.

    Args:
        file: PDF file upload.

    Returns:
        Extracted text from PDF.

    Raises:
        HTTPException: If PDF reading fails.
    """
    try:
        pdf_reader = PdfReader(file.file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to read PDF: {str(e)}",
        )
    finally:
        file.file.close()


def get_parent_agent() -> ParentAgent:
    """Get or create the parent agent singleton.

    Returns:
        ParentAgent instance.
    """
    global _parent_agent
    if _parent_agent is None:
        _parent_agent = ParentAgent()
    return _parent_agent


def get_current_user_id(authorization: str = None) -> Optional[str]:
    """Get current user ID from Authorization header.

    Args:
        authorization: Bearer token header.

    Returns:
        User ID or None if not authenticated.
    """
    if not authorization:
        return None

    try:
        if not authorization.startswith("Bearer "):
            return None

        token = authorization.split(" ")[1]

        auth_service = get_auth_service()
        user = auth_service.verify_token(token)

        if user:
            return user.id
        return None

    except Exception:
        return None

def save_screening_to_history(
    user_id: str,
    job_description: str,
    resume_text: str,
    response: HRScreeningResponse,
) -> Optional[ScreeningHistoryResponse]:
    """Save screening result to user history.

    Args:
        user_id: User ID.
        job_description: Job description used.
        resume_text: Resume text (will be hashed).
        response: Screening response.

    Returns:
        Created history record or None.
    """
    if not user_id:
        return None

    try:
        history_service = get_history_service()

        return history_service.add_screening_record(
            user_id=user_id,
            job_description=job_description,
            resume_text=resume_text,
            final_score=response.final_score,
            shortlist=response.shortlist,
            decision=(
                response.decision.value
                if hasattr(response.decision, "value")
                else response.decision
            ),
            matched_skills=response.matched_skills or [],
            missing_skills=response.missing_skills or [],
        )
    except Exception:
        return None


@router.post("/screen", response_model=HRScreeningResponse)
async def screen_resume(
    request: HRScreeningRequest,
    authorization: str = Header(None),
) -> HRScreeningResponse:
    """Screen a resume against a job description.

    This endpoint uses a multi-agent system to:
        - Match skills between resume and job description
        - Evaluate candidate experience
        - Analyze project relevance
        - Detect potential bias
        - Produce a final hiring recommendation

    Args:
        request: HRScreeningRequest with resume_text and job_description.
        authorization: Bearer token header (optional).

    Returns:
        HRScreeningResponse with final decision and reasoning.
    """
    # Validate input
    if not request.resume_text or not request.resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume text cannot be empty",
        )

    if not request.job_description or not request.job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty",
        )

    # Get current user ID (if authenticated)
    user_id = get_current_user_id(authorization)

    # Get parent agent and run screening
    agent = get_parent_agent()
    response = agent.screen(
        job_description=request.job_description,
        resume_text=request.resume_text,
    )

    # Save to history if user is authenticated
    if user_id:
        save_screening_to_history(
            user_id=user_id,
            job_description=request.job_description,
            resume_text=request.resume_text,
            response=response,
        )

    return response


@router.post("/screen/authenticated")
async def screen_resume_authenticated(
    request: HRScreeningRequest,
    authorization: str = Header(...),
) -> Dict[str, Any]:
    """Screen a resume and save to user history.

    This endpoint requires authentication and automatically saves
    the screening result to the user's history.

    Args:
        request: HRScreeningRequest with resume_text and job_description.
        authorization: Bearer token header (required).

    Returns:
        Dict with screening response and history record.
    """
    # Validate input
    if not request.resume_text or not request.resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume text cannot be empty",
        )

    if not request.job_description or not request.job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty",
        )

    # Get current user ID
    user_id = get_current_user_id(authorization)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get parent agent and run screening
    agent = get_parent_agent()
    response = agent.screen(
        job_description=request.job_description,
        resume_text=request.resume_text,
    )

    # Save to history
    history_record = save_screening_to_history(
        user_id=user_id,
        job_description=request.job_description,
        resume_text=request.resume_text,
        response=response,
    )

    return {
        "screening": response,
        "history_record": history_record,
    }


@router.post("/screen/pdf", response_model=HRScreeningResponse)
async def screen_resume_pdf(
    job_description: str,
    resume_file: UploadFile = File(...),
    authorization: str = Header(None),
) -> HRScreeningResponse:
    """Screen a resume PDF file against a job description.

    This endpoint accepts a PDF file upload and extracts text from it
    before processing through the multi-agent screening system.

    Args:
        job_description: Job description as query parameter.
        resume_file: PDF resume file upload.
        authorization: Bearer token header (optional).

    Returns:
        HRScreeningResponse with final decision and reasoning.
    """
    # Validate job description
    if not job_description or not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty",
        )

    # Validate file type
    if not resume_file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported",
        )

    # Extract text from PDF
    resume_text = extract_text_from_pdf(resume_file)

    if not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from PDF",
        )

    # Get current user ID (if authenticated)
    user_id = get_current_user_id(authorization)

    # Get parent agent and run screening
    agent = get_parent_agent()
    response = agent.screen(
        job_description=job_description,
        resume_text=resume_text,
    )

    # Save to history if user is authenticated
    if user_id:
        save_screening_to_history(
            user_id=user_id,
            job_description=job_description,
            resume_text=resume_text,
            response=response,
        )

    return response


@router.post("/screen/pdf/authenticated")
async def screen_resume_pdf_authenticated(
    job_description: str,
    resume_file: UploadFile = File(...),
    authorization: str = Header(...),
) -> Dict[str, Any]:
    """Screen a resume PDF and save to user history.

    This endpoint requires authentication and automatically saves
    the screening result to the user's history.

    Args:
        job_description: Job description as query parameter.
        resume_file: PDF resume file upload.
        authorization: Bearer token header (required).

    Returns:
        Dict with screening response and history record.
    """
    # Validate job description
    if not job_description or not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty",
        )

    # Validate file type
    if not resume_file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported",
        )

    # Get current user ID
    user_id = get_current_user_id(authorization)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract text from PDF
    resume_text = extract_text_from_pdf(resume_file)

    if not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from PDF",
        )

    # Get parent agent and run screening
    agent = get_parent_agent()
    response = agent.screen(
        job_description=job_description,
        resume_text=resume_text,
    )

    # Save to history
    history_record = save_screening_to_history(
        user_id=user_id,
        job_description=job_description,
        resume_text=resume_text,
        response=response,
    )

    return {
        "screening": response,
        "history_record": history_record,
    }


@router.post("/screen/mock", response_model=HRScreeningResponse)
async def screen_resume_mock(
    request: HRScreeningRequest,
    authorization: str = Header(None),
) -> HRScreeningResponse:
    """Screen a resume using mock LLM responses (for testing).

    This endpoint uses predefined mock responses instead of calling
    the actual Groq API, useful for testing and development.

    Args:
        request: HRScreeningRequest with resume_text and job_description.
        authorization: Bearer token header (optional).

    Returns:
        HRScreeningResponse with mock decision and reasoning.
    """
    # Reset and enable mock mode
    reset_groq_client()
    client = get_groq_client(mock_mode=True)

    # Create agent with mock client
    agent = ParentAgent(groq_client=client)
    response = agent.screen(
        job_description=request.job_description,
        resume_text=request.resume_text,
    )

    # Get current user ID (if authenticated)
    user_id = get_current_user_id(authorization)

    # Save to history if user is authenticated
    if user_id:
        save_screening_to_history(
            user_id=user_id,
            job_description=request.job_description,
            resume_text=request.resume_text,
            response=response,
        )

    return response


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint.

    Returns:
        Status message.
    """
    return {"status": "healthy", "service": "HR Resume Screening API"}


@router.post("/reset")
async def reset_agent() -> Dict[str, str]:
    """Reset the agent state (useful for testing).

    Returns:
        Reset status message.
    """
    global _parent_agent
    _parent_agent = None
    reset_groq_client()
    return {"status": "reset", "message": "Agent state cleared"}


@router.post("/test", response_model=HRScreeningResponse)
async def test_screen_resume_pdf(
    resume_file: UploadFile = File(...),
    authorization: str = Header(None),
) -> HRScreeningResponse:
    """Test endpoint: Screen a PDF resume using default job description.

    This endpoint accepts a PDF resume and uses the predefined default
    job description for testing purposes.

    Args:
        resume_file: PDF file containing the resume.
        authorization: Bearer token header (optional).

    Returns:
        HRScreeningResponse with screening results.
    """
    # Extract text from PDF
    resume_text = extract_text_from_pdf(resume_file)

    # Get parent agent
    agent = get_parent_agent()

    # Screen the resume
    response = agent.screen(
        job_description=DEFAULT_JOB_DESCRIPTION.strip(),
        resume_text=resume_text,
    )

    # Get current user ID (if authenticated)
    user_id = get_current_user_id(authorization)

    # Save to history if user is authenticated
    if user_id:
        save_screening_to_history(
            user_id=user_id,
            job_description=DEFAULT_JOB_DESCRIPTION.strip(),
            resume_text=resume_text,
            response=response,
        )

    return response


__all__ = ["router"]

