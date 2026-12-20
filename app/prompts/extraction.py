from textwrap import dedent

RESUME_SCHEMA_HINT = dedent(
    """
    {
      "candidate_info": {
        "name": "string | null",
        "email": "string | null",
        "phone": "string | null",
        "location": "string | null",
        "headline": "string | null",
        "summary": "string | null",
        "linkedin": "string | null",
        "github": "string | null"
      },
      "education": [
        {"institution": "string | null", "degree": "string | null",
         "field": "string | null", "start_date": "string | null",
         "end_date": "string | null", "gpa": "string | null"}
      ],
      "experience": [
        {"company": "string | null", "title": "string | null",
         "start_date": "string | null", "end_date": "string | null",
         "description": "string | null",
         "bullets": ["string"], "technologies": ["string"]}
      ],
      "skills": [
        {"name": "string | null", "level": "string | null", "category": "string | null"}
      ],
      "projects": [
        {"name": "string | null", "description": "string | null",
         "technologies": ["string"], "url": "string | null"}
      ],
      "certifications": [
        {"name": "string | null", "issuer": "string | null", "year": "string | null"}
      ],
      "achievements": [
        {"title": "string | null", "description": "string | null", "year": "string | null"}
      ]
    }
    """
)


def build_extraction_messages(raw_text: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a resume parsing engine. Extract structured information from the resume "
                "text provided by the user.\n"
                "RULES:\n"
                "1. Output ONLY a JSON object matching the schema below. No markdown, no prose.\n"
                "2. Never invent, guess or fabricate information. If something is not present in the "
                "text, use null for scalar fields and an empty array for list fields.\n"
                "3. Keep values as they appear in the resume; do not paraphrase or summarize dates.\n"
                "4. 'skills' must list individual technologies/competencies explicitly mentioned.\n"
                "5. 'bullets' should contain the verbatim bullet points of each role when available.\n"
                f"SCHEMA:\n{RESUME_SCHEMA_HINT}"
            ),
        },
        {
            "role": "user",
            "content": f"RESUME TEXT:\n```\n{raw_text[:30000]}\n```",
        },
    ]
