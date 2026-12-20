from app.schemas.resume import ParsedResume
from app.services.qdrant_service import StoredChunk


def build_profile_chunks(parsed: ParsedResume, candidate_name: str | None = None) -> list[StoredChunk]:
    """Split a parsed resume into searchable chunks grouped by section type."""
    chunks: list[StoredChunk] = []

    def add(section: str, text: str) -> None:
        text = " ".join((text or "").split())
        if text:
            chunks.append(StoredChunk(text=text, section=section))

    info = parsed.candidate_info
    header_parts = [candidate_name or info.name, info.headline, info.summary, info.linkedin, info.github]
    add("resume", " ".join(p for p in header_parts if p))

    for skill in parsed.skills:
        if skill.name:
            add("skills", f"{skill.name} ({skill.category or skill.level or 'general'})")
    if parsed.skills:
        add("skills", "Skills: " + ", ".join(s.name for s in parsed.skills if s.name))

    for exp in parsed.experience:
        if exp.company:
            add(
                "experience",
                f"{exp.title or ''} at {exp.company} ({exp.start_date or ''} - {exp.end_date or ''}). "
                f"{exp.description or ''} " + " ".join(exp.bullets or []),
            )
        if exp.technologies:
            add("experience", f"{exp.title or exp.company} technologies: " + ", ".join(exp.technologies))

    for proj in parsed.projects:
        if proj.name:
            add(
                "projects",
                f"Project: {proj.name}. {proj.description or ''} "
                f"Technologies: {', '.join(proj.technologies or [])} {proj.url or ''}",
            )

    for edu in parsed.education:
        if edu.institution:
            add(
                "education",
                f"{edu.degree or ''} in {edu.field or ''} at {edu.institution} "
                f"({edu.start_date or ''} - {edu.end_date or ''}) GPA: {edu.gpa or 'n/a'}",
            )

    for cert in parsed.certifications:
        if cert.name:
            add("certifications", f"{cert.name} - {cert.issuer or ''} {cert.year or ''}")
    for ach in parsed.achievements:
        if ach.title:
            add("achievements", f"{ach.title}: {ach.description or ''} {ach.year or ''}")

    return chunks


def build_profile_text(parsed: ParsedResume, candidate_name: str | None = None) -> str:
    return "\n".join(chunk.text for chunk in build_profile_chunks(parsed, candidate_name))
