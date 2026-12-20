import re
from statistics import fmean

from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.prompts.ranking import build_job_skill_extraction_messages
from app.schemas.ranking import RankedCandidate, RankingRequest, RankingResponse
from app.schemas.resume import ParsedResume
from app.services.embedding_service import EmbeddingService, cosine_similarity
from app.services.groq_service import GroqService
from app.services.persistence import latest_resume_for_candidate, list_indexed_resumes
from app.services.profile_builder import build_profile_text
from app.services.qdrant_service import QdrantService

STOP_WORDS = {
    "the", "and", "with", "for", "you", "will", "our", "are", "this", "that",
    "have", "has", "from", "your", "who", "what", "when", "where", "role",
    "team", "work", "job", "experience", "years", "year", "ability", "able",
    "including", "into", "across", "within", "other", "such", "also", "plus",
    "etc", "use", "used", "using", "strong", "good", "best", "knowledge",
    "skills", "skill", "proven", "preferred", "required", "requirements",
    "responsibilities", "responsibility", "candidate", "candidates", "new",
    "company", "should", "can", "may", "need", "needs", "must", "help",
    "helping", "great", "large", "small", "fast", "well", "plus", "minimum",
    "relevant", "degree", "bachelor", "master", "preferred", "plus",
}


class RankingAgent:
    """Ranks candidates against a job requirement using embeddings + Qdrant similarity."""

    def __init__(
        self,
        groq_service: GroqService,
        qdrant_service: QdrantService,
        embedding_service: EmbeddingService,
    ) -> None:
        self.groq = groq_service
        self.qdrant = qdrant_service
        self.embeddings = embedding_service

    def rank(self, session: Session, payload: RankingRequest) -> RankingResponse:
        resumes = self._target_resumes(session, payload.candidate_ids)
        job_skills = self._extract_job_skills(payload.job_title, payload.job_description)
        job_vector = self.embeddings.embed(payload.job_description)

        ranked: list[RankedCandidate] = []
        for resume in resumes:
            parsed = ParsedResume.model_validate(resume.parsed_data)
            candidate = resume.candidate
            profile_text = build_profile_text(parsed, candidate.name)

            hits = self.qdrant.search(candidate.id, payload.job_description, limit=5)
            if hits:
                semantic = max(0.0, min(1.0, fmean(h["score"] for h in hits)))
            else:
                profile_vector = self.embeddings.embed(profile_text)
                semantic = cosine_similarity(job_vector, profile_vector)

            candidate_skills = {
                s.name.lower() for s in parsed.skills if s.name and s.name.strip()
            }
            matched = [s for s in job_skills if s.lower() in candidate_skills]
            missing = [s for s in job_skills if s.lower() not in candidate_skills]
            skill_ratio = len(matched) / len(job_skills) if job_skills else 0.0

            score = round(max(0.0, min(10.0, 10.0 * (0.7 * semantic + 0.3 * skill_ratio))), 2)

            ranked.append(
                RankedCandidate(
                    candidate_id=candidate.id,
                    resume_id=resume.id,
                    candidate_name=candidate.name,
                    score=score,
                    similarity=round(semantic, 4),
                    matched_skills=matched,
                    missing_skills=missing,
                    summary=self._candidate_summary(parsed),
                )
            )

        ranked.sort(key=lambda item: item.score, reverse=True)
        return RankingResponse(job_title=payload.job_title, ranking=ranked)

    def _target_resumes(
        self, session: Session, candidate_ids: list[str] | None
    ) -> list[Resume]:
        if candidate_ids:
            resumes = [
                latest_resume_for_candidate(session, candidate_id)
                for candidate_id in candidate_ids
            ]
            return [
                resume
                for resume in resumes
                if resume is not None and resume.parsed_data and resume.embedding_status == "indexed"
            ]
        return [
            resume
            for resume in list_indexed_resumes(session)
            if resume.parsed_data
        ]

    def _extract_job_skills(self, job_title: str | None, job_description: str) -> list[str]:
        try:
            data = self.groq.chat_json(
                build_job_skill_extraction_messages(job_title, job_description),
                temperature=0.0,
            )
            skills = [s.strip() for s in data.get("skills", []) if s and s.strip()]
            if skills:
                return skills
        except Exception:
            pass
        tokens = re.findall(r"[A-Za-z][A-Za-z0-9+#.]{1,29}", job_description.lower())
        return [t for t in tokens if t not in STOP_WORDS][:30]

    @staticmethod
    def _candidate_summary(parsed: ParsedResume) -> str:
        headline = parsed.candidate_info.headline or parsed.candidate_info.summary
        if headline:
            return headline[:300]
        return None
