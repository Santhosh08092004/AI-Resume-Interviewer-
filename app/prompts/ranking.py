def build_job_skill_extraction_messages(job_title: str | None, job_description: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You extract structured requirements from a job posting.\n"
                "Output ONLY JSON:\n"
                '{"skills": ["list of required skills/technologies"], '
                '"keywords": ["list of important role keywords"]}\n'
                "Extract only skills explicitly required or strongly implied by the posting."
            ),
        },
        {
            "role": "user",
            "content": (
                f"JOB TITLE: {job_title or 'Not specified'}\n\n"
                f"JOB DESCRIPTION:\n{job_description[:8000]}"
            ),
        },
    ]
