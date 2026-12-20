from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.resume_agent import ResumeAgent
from app.api.deps import get_resume_agent
from app.db.session import get_db
from app.models.resume import Resume
from app.schemas.common import UploadResponse
from app.schemas.resume import ResumeOut

router = APIRouter(tags=["resumes"])


@router.post("/resumes/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    resume_agent: ResumeAgent = Depends(get_resume_agent),
) -> UploadResponse:
    content = await file.read()
    original_filename = file.filename or "resume.pdf"
    return resume_agent.process_upload(db, original_filename, content)


@router.get("/resumes", response_model=list[ResumeOut])
def list_resumes(db: Session = Depends(get_db)) -> list[ResumeOut]:
    resumes = db.scalars(select(Resume).order_by(Resume.created_at.desc())).all()
    return [ResumeOut.model_validate(r) for r in resumes]

