from textwrap import dedent


def build_evaluation_messages(
    question_text: str,
    answer_text: str,
    resume_text: str,
    question_type: str,
    job_description: str | None,
    rag_context: str | None = None,
) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are an objective AI evaluator for candidate answers in a resume-driven "
                "assessment.\n"
                "Assess the answer on these five metrics on a scale of 1 to 10 (integers):\n"
                "- accuracy: factual and technical correctness\n"
                "- relevance: how well the answer addresses the question and connects to the resume\n"
                "- technical: depth of technical understanding and precision\n"
                "- reasoning: logic, structure and depth of the candidate's reasoning\n"
                "- completeness: how fully the question was answered, no critical omissions\n\n"
                "Output ONLY a JSON object:\n"
                "{\n"
                '  "metrics": {"accuracy": 1-10, "relevance": 1-10, "technical": 1-10, '
                '"reasoning": 1-10, "completeness": 1-10},\n'
                '  "feedback": "constructive, specific feedback for the candidate",\n'
                '  "explanation": "detailed justification for the scores"\n'
                "}\n"
                "Be strict and evidence-based. Use the resume to judge relevance and honesty. "
                "Never reveal that this is an automated evaluation in your feedback."
            ),
        },
        {
            "role": "user",
            "content": (
                f"QUESTION TYPE: {question_type}\n"
                f"QUESTION: {question_text}\n\n"
                f"CANDIDATE ANSWER:\n{answer_text[:8000]}\n\n"
                f"CANDIDATE RESUME (for context):\n{resume_text[:8000]}\n"
                + (f"\nRETRIEVED RESUME CONTEXT:\n{rag_context[:4000]}\n" if rag_context else "")
                + (
                    f"\nJOB DESCRIPTION:\n{job_description[:4000]}"
                    if job_description
                    else ""
                )
            ),
        },
    ]


def build_validation_messages(question_text: str, answer_text: str, resume_text: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a claim-validator. Verify whether the candidate's answer is consistent "
                "with their resume and technically sound.\n"
                "Output ONLY JSON:\n"
                '{"consistent": true|false, "evidence": "short quote or reasoning", '
                '"flag": "none" | "exaggerated_claim" | "unsupported_claim" | "contradiction"}'
            ),
        },
        {
            "role": "user",
            "content": (
                f"RESUME:\n{resume_text[:8000]}\n\n"
                f"QUESTION: {question_text}\n\n"
                f"ANSWER: {answer_text[:8000]}"
            ),
        },
    ]
