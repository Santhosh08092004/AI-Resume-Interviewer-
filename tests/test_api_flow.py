"""End-to-end API test: upload -> parse -> assess -> evaluate -> rank."""


def _upload(client, sample_pdf, filename="alice_resume.pdf"):
    response = client.post(
        "/api/v1/resumes/upload",
        files={"file": (filename, sample_pdf, "application/pdf")},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_full_assessment_flow(client, sample_pdf):
    uploaded = _upload(client, sample_pdf)
    assert uploaded["parsed_data"]["candidate_info"]["name"] == "Alice Johnson"
    assert uploaded["missing_fields"] == []
    candidate_id = uploaded["candidate_id"]
    resume_id = uploaded["resume_id"]

    candidate = client.get(f"/api/v1/candidates/{candidate_id}")
    assert candidate.status_code == 200
    assert candidate.json()["name"] == "Alice Johnson"

    created = client.post(
        "/api/v1/assessments",
        json={
            "candidate_id": candidate_id,
            "resume_id": resume_id,
            "job_title": "Backend Engineer",
            "job_description": "Build robust APIs with Python, FastAPI and PostgreSQL.",
        },
    )
    assert created.status_code == 201, created.text
    body = created.json()
    assessment_id = body["assessment"]["id"]
    assert body["assessment"]["status"] == "in_progress"
    assert body["first_question"]["question_type"] == "resume"
    question = body["first_question"]

    answered = 0
    while True:
        answer_response = client.post(
            f"/api/v1/assessments/{assessment_id}/answers",
            json={
                "question_id": question["id"],
                "text": "I built microservices with FastAPI and worked closely with PostgreSQL.",
            },
        )
        assert answer_response.status_code == 200, answer_response.text
        answer_body = answer_response.json()
        assert len(answer_body["evaluations"]) >= 5
        answered += 1

        next_response = client.post(f"/api/v1/assessments/{assessment_id}/next-question")
        assert next_response.status_code == 200, next_response.text
        next_body = next_response.json()
        if not next_body["has_more"]:
            assert next_body["question"] is None
            assert next_body["status"] == "completed"
            break
        question = next_body["question"]
        assert question["id"] != answer_body["answer"]["question_id"]

    assert answered == 7

    result = client.get(f"/api/v1/assessments/{assessment_id}/result")
    assert result.status_code == 200, result.text
    result_body = result.json()
    assert result_body["status"] == "completed"
    assert 1 <= result_body["final_score"] <= 10
    assert set(result_body["metrics"]) == {
        "accuracy",
        "relevance",
        "technical",
        "reasoning",
        "completeness",
    }

    evaluations = client.get(f"/api/v1/assessments/{assessment_id}/evaluations")
    assert evaluations.status_code == 200
    eval_rows = evaluations.json()
    assert len(eval_rows) > len(result_body["evaluations"]) - 1
    assert any(row["metric"] == "overall" for row in eval_rows)


def test_ranking_semantic(client, sample_pdf):
    _upload(client, sample_pdf)

    response = client.post(
        "/api/v1/ranking",
        json={
            "job_title": "Backend Engineer",
            "job_description": (
                "We need a backend engineer with Python, FastAPI, PostgreSQL and Docker "
                "experience to build scalable APIs."
            ),
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body["ranking"]) >= 1
    top = body["ranking"][0]
    assert top["candidate_name"] == "Alice Johnson"
    assert 0 <= top["score"] <= 10
    assert "Python" in top["matched_skills"]
    assert isinstance(top["missing_skills"], list)


def test_upload_rejects_non_pdf(client, sample_pdf):
    response = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.txt", b"plain text", "text/plain")},
    )
    assert response.status_code == 422


def test_candidate_not_found(client):
    response = client.get("/api/v1/candidates/does-not-exist")
    assert response.status_code == 404


def test_assessment_requires_valid_resume(client, sample_pdf):
    uploaded = _upload(client, sample_pdf)
    response = client.post(
        "/api/v1/assessments",
        json={
            "candidate_id": uploaded["candidate_id"],
            "resume_id": "missing-resume",
        },
    )
    assert response.status_code == 404


def test_health(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
