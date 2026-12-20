from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.session import get_db
from app.models.candidate import Candidate
from app.schemas.common import CandidateOut
from app.services.persistence import get_candidate

router = APIRouter(tags=["candidates"])


@router.get("/candidates", response_model=list[CandidateOut])
def list_candidates(db: Session = Depends(get_db)) -> list[CandidateOut]:
    candidates = db.scalars(select(Candidate).order_by(Candidate.created_at.desc())).all()
    return [CandidateOut.model_validate(c) for c in candidates]


@router.get("/candidates/{candidate_id}", response_model=CandidateOut)
def read_candidate(candidate_id: str, db: Session = Depends(get_db)) -> CandidateOut:
    candidate = get_candidate(db, candidate_id)
    if candidate is None:
        raise NotFoundError("Candidate not found")
    return CandidateOut.model_validate(candidate)

