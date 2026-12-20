"""Deterministic fakes for external services (Groq and Qdrant)."""

import re


def fake_chat_json(self, messages, **kwargs):
    system = messages[0]["content"] if messages else ""
    user = messages[-1]["content"] if messages else ""

    if "resume parsing engine" in system:
        return {
            "candidate_info": {
                "name": "Alice Johnson",
                "email": "alice.johnson@example.com",
                "phone": "+1-555-0100",
                "location": "San Francisco, CA",
                "headline": "Backend Engineer",
                "summary": "Python developer focused on APIs and distributed systems.",
                "linkedin": "https://linkedin.com/in/alicejohnson",
                "github": "https://github.com/alicej",
            },
            "education": [
                {
                    "institution": "State University",
                    "degree": "BSc",
                    "field": "Computer Science",
                    "start_date": "2012",
                    "end_date": "2016",
                    "gpa": "3.8",
                }
            ],
            "experience": [
                {
                    "company": "TechCorp",
                    "title": "Backend Engineer",
                    "start_date": "2018",
                    "end_date": "Present",
                    "description": "Built REST APIs with Python and FastAPI.",
                    "bullets": [
                        "Designed FastAPI microservices.",
                        "Worked with PostgreSQL and Docker.",
                    ],
                    "technologies": ["Python", "FastAPI", "PostgreSQL", "Docker"],
                }
            ],
            "skills": [
                {"name": "Python", "level": "expert", "category": "language"},
                {"name": "FastAPI", "level": "advanced", "category": "framework"},
                {"name": "PostgreSQL", "level": "advanced", "category": "database"},
                {"name": "Docker", "level": "intermediate", "category": "devops"},
            ],
            "projects": [
                {
                    "name": "Resume AI",
                    "description": "RAG-based resume assessment platform.",
                    "technologies": ["Python", "FastAPI", "Qdrant"],
                    "url": "https://github.com/alicej/resume-ai",
                }
            ],
            "certifications": [
                {"name": "AWS Solutions Architect", "issuer": "AWS", "year": "2021"}
            ],
            "achievements": [
                {
                    "title": "Hackathon winner",
                    "description": "Won the city hackathon 2019",
                    "year": "2019",
                }
            ],
        }

    if "live conversation" in system:
        return {"text": "Could you elaborate on the trade-offs you just mentioned?"}

    if "expert technical interviewer" in system:
        match = re.search(r"QUESTION TYPE: (\w+)", user)
        question_type = match.group(1) if match else "resume"
        return {"text": f"{question_type} question grounded in the resume"}

    if "objective AI evaluator" in system:
        return {
            "metrics": {
                "accuracy": 8,
                "relevance": 7,
                "technical": 8,
                "reasoning": 7,
                "completeness": 8,
            },
            "feedback": "Solid answer overall.",
            "explanation": "The answer was technically correct and well structured.",
        }

    if "claim-validator" in system:
        return {
            "consistent": True,
            "evidence": "The resume mentions the relevant skill.",
            "flag": "none",
        }

    if "extract structured requirements" in system:
        return {
            "skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
            "keywords": ["backend"],
        }

    raise AssertionError(f"Unhandled prompt in fake_chat_json: {system[:120]}")


def fake_chat(self, messages, **kwargs):
    return "This is a fake RAG answer based on the retrieved context."


def fake_index_candidate(self, candidate_id, resume_id, chunks):
    return len(chunks)


def fake_search(self, candidate_id, query_text, limit=5):
    return [
        {
            "score": 0.9,
            "section": "skills",
            "text": "Python FastAPI PostgreSQL Docker",
            "candidate_id": candidate_id,
            "resume_id": "resume-id",
        },
        {
            "score": 0.8,
            "section": "experience",
            "text": "Backend Engineer at TechCorp",
            "candidate_id": candidate_id,
            "resume_id": "resume-id",
        },
    ]


def fake_ensure_collection(self):
    return None


def fake_delete_candidate(self, candidate_id):
    return None
