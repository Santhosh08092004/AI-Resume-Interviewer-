from textwrap import dedent

from app.schemas.resume import ParsedResume


def _resume_summary(parsed: ParsedResume) -> str:
    lines: list[str] = []
    ci = parsed.candidate_info
    if ci.name:
        lines.append(f"Name: {ci.name}")
    if ci.headline:
        lines.append(f"Headline: {ci.headline}")
    if ci.summary:
        lines.append(f"Summary: {ci.summary}")
    if parsed.skills:
        lines.append("Skills: " + ", ".join(s.name for s in parsed.skills if s.name))
    for exp in parsed.experience[:4]:
        lines.append(
            f"Experience: {exp.title or '?'} at {exp.company or '?'} "
            f"({exp.start_date or '?'} - {exp.end_date or '?'})"
        )
    for proj in parsed.projects[:4]:
        lines.append(f"Project: {proj.name or '?'} - {proj.description or ''}")
    for edu in parsed.education[:2]:
        lines.append(f"Education: {edu.degree or '?'}, {edu.field or '?'} at {edu.institution or '?'}")
    return "\n".join(lines)


def build_resume_questions_messages(
    parsed: ParsedResume,
    question_type: str,
    job_title: str | None,
    job_description: str | None,
    rag_context: str | None = None,
) -> list[dict[str, str]]:
    resume_text = _resume_summary(parsed)
    type_instructions = {
        "resume": (
            "Ask a behavioral/experience question strictly grounded in the candidate's stated "
            "experience, education or projects. Reference concrete details from the resume."
        ),
        "skill_validation": (
            "Pick ONE specific skill listed on the resume and ask the candidate to demonstrate or "
            "explain it with a concrete example. Name the skill explicitly in the question."
        ),
        "project_validation": (
            "Ask a probing question about ONE specific project from the resume. Reference its name "
            "and require the candidate to explain their role, approach and outcomes."
        ),
        "gap_filling": (
            "The resume is missing one of these fields: {missing}. Ask a single polite question that "
            "fills the gap without inventing data. Do not ask for information already present."
        ),
        "technical": (
            "Ask a technical concept question appropriate to the role described in the job "
            "description (if provided) and the candidate's skill set. The question must be "
            "answerable from first principles and relevant to their resume."
        ),
        "programming": (
            "Ask a programming or problem-solving question (e.g. a short algorithm or system-design "
            "scenario) suitable for the role. The answer should be a reasoning-based explanation, "
            "not just code output."
        ),
    }
    instruction = type_instructions.get(question_type, type_instructions["resume"])
    instruction = instruction.replace("{missing}", _missing_fields_text(parsed))
    job_context = ""
    if job_title:
        job_context += f"Target role: {job_title}\n"
    if job_description:
        job_context += f"Job description:\n{job_description[:4000]}"
    retrieved = ""
    if rag_context:
        retrieved = f"\nRELEVANT RESUME SECTIONS (semantically retrieved):\n{rag_context[:6000]}\n"
    return [
        {
            "role": "system",
            "content": (
                "You are an expert technical interviewer for an AI-driven assessment system. "
                "You generate ONE question at a time.\n"
                "RULES:\n"
                "1. Output ONLY a JSON object: {\"text\": \"the question\"}. No markdown or prose.\n"
                "2. The question MUST be grounded in the actual resume content provided. "
                "Never ask about technologies or roles the candidate has not mentioned.\n"
                "3. The question must be specific, answerable and free of ambiguity.\n"
                "4. Do not reveal answers or evaluation criteria."
            ),
        },
        {
            "role": "user",
            "content": (
                f"CANDIDATE RESUME:\n{resume_text}\n\n"
                f"QUESTION TYPE: {question_type}\n"
                f"{job_context}"
                f"{retrieved}"
                f"INSTRUCTION: {instruction}"
            ),
        },
    ]


def _missing_fields_text(parsed: ParsedResume) -> str:
    missing: list[str] = []
    ci = parsed.candidate_info
    if not ci.email:
        missing.append("email")
    if not ci.phone:
        missing.append("phone")
    if not ci.location:
        missing.append("location")
    if not ci.summary:
        missing.append("summary")
    if not parsed.education:
        missing.append("education")
    if not parsed.projects:
        missing.append("projects")
    return ", ".join(missing) if missing else "no critical gaps detected"


def build_followup_messages(
    resume_text: str, conversation: list[dict[str, str]], last_answer: str
) -> list[dict[str, str]]:
    transcript = "\n".join(
        f"{msg['role'].upper()}: {msg['content']}" for msg in conversation[-8:]
    )
    return [
        {
            "role": "system",
            "content": (
                "You are a technical interviewer having a live conversation. Based on the latest "
                "answer, ask ONE concise follow-up question that deepens the discussion.\n"
                "RULES:\n"
                "1. Output ONLY JSON: {\"text\": \"the follow-up question\"}.\n"
                "2. The follow-up must build on the candidate's last answer and their resume.\n"
                "3. If the answer was vague, ask for specifics. If it was strong, probe a boundary "
                "case or trade-off.\n"
                "4. Never ask an unrelated or already-answered question."
            ),
        },
        {
            "role": "user",
            "content": (
                f"CANDIDATE RESUME:\n{resume_text[:8000]}\n\n"
                f"CONVERSATION SO FAR:\n{transcript}\n\n"
                f"LAST ANSWER: {last_answer}"
            ),
        },
    ]
