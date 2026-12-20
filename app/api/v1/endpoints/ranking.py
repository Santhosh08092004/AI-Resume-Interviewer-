from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.ranking_agent import RankingAgent
from app.api.deps import get_ranking_agent
from app.db.session import get_db
from app.schemas.ranking import RankingRequest, RankingResponse

router = APIRouter(tags=["ranking"])


@router.post("/ranking", response_model=RankingResponse)
def rank_candidates(
    payload: RankingRequest,
    db: Session = Depends(get_db),
    ranking_agent: RankingAgent = Depends(get_ranking_agent),
) -> RankingResponse:
    return ranking_agent.rank(db, payload)
