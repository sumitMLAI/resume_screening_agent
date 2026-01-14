"""
History Service.

Business logic for user screening history management.
"""

from datetime import datetime, timezone
from typing import Any, List, Optional

from app.database.db import get_db, HISTORY_COLLECTION
from app.schemas.user import (
    ScreeningHistoryResponse,
)
from app.services.base import BaseService
from app.utils.auth import generate_record_id, hash_resume_text


class HistoryService(BaseService):
    """Service class for screening history operations.

    Features:
        - Store screening history with resume hash
        - Keep last 50 records per user
        - Query history by user ID
    """

    MAX_HISTORY_PER_USER = 50

    def __init__(self) -> None:
        """Initialize history service."""
        super().__init__(name="HistoryService")
        self.db = get_db()

    def get_db(self) -> Any:
        """Get database instance.

        Returns:
            Database instance.
        """
        return self.db

    def _get_collection(self) -> Any:
        """Get history collection.

        Returns:
            History collection.
        """
        return self.db.get_collection(HISTORY_COLLECTION)

    def add_screening_record(
        self,
        user_id: str,
        job_description: str,
        resume_text: str,
        final_score: float,
        shortlist: bool,
        decision: str,
        matched_skills: List[str],
        missing_skills: List[str],
    ) -> ScreeningHistoryResponse:
        """Add a new screening record for a user.

        This method automatically manages the history limit by:
            1. Adding the new record
            2. Removing old records if exceeding MAX_HISTORY_PER_USER

        Args:
            user_id: User ID who performed screening.
            job_description: Job description used.
            resume_text: Resume text (will be hashed).
            final_score: Final screening score.
            shortlist: Whether candidate was shortlisted.
            decision: Screening decision.
            matched_skills: List of matched skills.
            missing_skills: List of missing skills.

        Returns:
            Created screening history response.
        """
        collection = self._get_collection()

        # Create record ID and hash resume
        record_id = generate_record_id()
        resume_hash = hash_resume_text(resume_text)

        # Get current timestamp
        now = datetime.now(timezone.utc)

        # Truncate job description if too long
        truncated_jd = (
            job_description[:500] + "..."
            if len(job_description) > 500
            else job_description
        )

        # Create record document
        record_doc = {
            "_id": record_id,
            "user_id": user_id,
            "job_description": truncated_jd,
            "resume_text_hash": resume_hash,
            "final_score": final_score,
            "shortlist": shortlist,
            "decision": decision,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "created_at": now,
        }

        # Insert record
        collection.insert_one(record_doc)

        # Remove old records to maintain max history limit
        self._cleanup_old_records(user_id, record_id)

        return ScreeningHistoryResponse(
            id=record_doc["_id"],
            user_id=record_doc["user_id"],
            job_description=record_doc["job_description"],
            resume_text_hash=record_doc["resume_text_hash"],
            final_score=record_doc["final_score"],
            shortlist=record_doc["shortlist"],
            decision=record_doc["decision"],
            matched_skills=record_doc["matched_skills"],
            missing_skills=record_doc["missing_skills"],
            created_at=now.isoformat(),
        )

    def _cleanup_old_records(
        self,
        user_id: str,
        current_record_id: str,
    ) -> None:
        """Remove old records to maintain max history limit.

        Args:
            user_id: User ID.
            current_record_id: ID of the current record (to exclude).
        """
        collection = self._get_collection()

        # Find user's records, excluding current
        records = list(
            collection.find(
                {"user_id": user_id, "_id": {"$ne": current_record_id}},
                sort=[("created_at", -1)],
            )
        )

        # If exceeding max, remove oldest
        if len(records) >= self.MAX_HISTORY_PER_USER:
            records_to_remove = records[self.MAX_HISTORY_PER_USER - 1:]

            for record in records_to_remove:
                collection.delete_one({"_id": record["_id"]})

    def get_user_history(
        self,
        user_id: str,
        limit: int = 3,
    ) -> List[ScreeningHistoryResponse]:
        """Get screening history for a user.

        Args:
            user_id: User ID.
            limit: Maximum number of records to return (default: 3).

        Returns:
            List of screening history responses.
        """
        collection = self._get_collection()

        # Get records sorted by date (newest first)
        records = list(
            collection.find({"user_id": user_id}, sort=[("created_at", -1)])
            .limit(limit)
        )

        return [
            ScreeningHistoryResponse(
                id=record["_id"],
                user_id=record["user_id"],
                job_description=record["job_description"],
                resume_text_hash=record["resume_text_hash"],
                final_score=record["final_score"],
                shortlist=record["shortlist"],
                decision=record["decision"],
                matched_skills=record.get("matched_skills", []),
                missing_skills=record.get("missing_skills", []),
                created_at=(
                    record["created_at"].isoformat()
                    if hasattr(record["created_at"], "isoformat")
                    else record["created_at"]
                ),
            )
            for record in records
        ]

    def get_record_by_id(
        self,
        record_id: str,
    ) -> Optional[ScreeningHistoryResponse]:
        """Get a specific screening record by ID.

        Args:
            record_id: Record ID.

        Returns:
            Screening history response or None if not found.
        """
        collection = self._get_collection()

        record = collection.find_one({"_id": record_id})
        if not record:
            return None

        return ScreeningHistoryResponse(
            id=record["_id"],
            user_id=record["user_id"],
            job_description=record["job_description"],
            resume_text_hash=record["resume_text_hash"],
            final_score=record["final_score"],
            shortlist=record["shortlist"],
            decision=record["decision"],
            matched_skills=record.get("matched_skills", []),
            missing_skills=record.get("missing_skills", []),
            created_at=record["created_at"],
        )

    def get_history_count(self, user_id: str) -> int:
        """Get total count of screening records for a user.

        Args:
            user_id: User ID.

        Returns:
            Total count of records.
        """
        collection = self._get_collection()

        return collection.count_documents({"user_id": user_id})

    def delete_user_history(self, user_id: str) -> int:
        """Delete all history records for a user.

        Args:
            user_id: User ID.

        Returns:
            Number of deleted records.
        """
        collection = self._get_collection()

        result = collection.delete_many({"user_id": user_id})
        return result.deleted_count

    def delete_record(self, record_id: str, user_id: str) -> bool:
        """Delete a specific record (verifying ownership).

        Args:
            record_id: Record ID.
            user_id: User ID (for ownership verification).

        Returns:
            True if deleted, False otherwise.
        """
        collection = self._get_collection()

        result = collection.delete_one({
            "_id": record_id,
            "user_id": user_id,
        })

        return result.deleted_count > 0


# Singleton instance
_history_service: Optional[HistoryService] = None


def get_history_service() -> HistoryService:
    """Get history service singleton."""
    global _history_service
    if _history_service is None:
        _history_service = HistoryService()
    return _history_service


def reset_history_service() -> None:
    """Reset history service singleton."""
    global _history_service
    _history_service = None


__all__ = [
    "HistoryService",
    "get_history_service",
    "reset_history_service",
]

