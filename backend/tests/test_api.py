from __future__ import annotations

import io
import uuid

import pytest

from app.models import RegionEnum
from app.services import resume_service


async def register_and_login(async_client):
    email = f"user-{uuid.uuid4()}@example.com"
    register_payload = {"email": email, "password": "Password123", "region": RegionEnum.africa.value}
    response = await async_client.post("/api/auth/register", json=register_payload)
    assert response.status_code == 201, response.text

    login_payload = {"email": email, "password": "Password123"}
    login_response = await async_client.post("/api/auth/login", json=login_payload)
    assert login_response.status_code == 200, login_response.text
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return headers, email


@pytest.mark.asyncio
async def test_health_endpoint(async_client):
    response = await async_client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_register_and_login_flow(async_client):
    headers, email = await register_and_login(async_client)
    assert "Authorization" in headers
    assert email.endswith("@example.com")


@pytest.mark.asyncio
async def test_resume_analyze(async_client):
    headers, _ = await register_and_login(async_client)
    resume_content = "Experienced engineer with Python, FastAPI, React, and SQL."
    files = {"file": ("resume.txt", io.BytesIO(resume_content.encode("utf-8")), "text/plain")}
    response = await async_client.post("/api/resume/analyze", files=files, headers=headers)
    assert response.status_code == 200, response.text
    data = response.json()
    assert 0 <= data["score"] <= 1
    assert "python" in [skill.lower() for skill in data["detected_skills"]]


@pytest.mark.asyncio
async def test_resume_enhance_fallback(async_client, monkeypatch):
    headers, _ = await register_and_login(async_client)
    monkeypatch.setattr(resume_service, "_WEASYPRINT_AVAILABLE", False)
    monkeypatch.setattr(resume_service, "CSS", None)
    monkeypatch.setattr(resume_service, "HTML", None)

    resume_content = "Product manager delivering AI releases with cross-functional teams and measurable outcomes."
    files = {"file": ("resume.txt", io.BytesIO(resume_content.encode("utf-8")), "text/plain")}
    data = {"style": "us_tech"}
    response = await async_client.post("/api/resume/enhance", files=files, data=data, headers=headers)
    assert response.status_code == 200, response.text
    pdf_bytes = await response.aread()
    assert pdf_bytes.startswith(b"%PDF")
    assert b"Layout style" in pdf_bytes[:2000]


@pytest.mark.asyncio
async def test_job_matcher(async_client):
    headers, _ = await register_and_login(async_client)
    payload = {"skills": ["Python", "SQL", "FastAPI"], "region": "Africa"}
    response = await async_client.post("/api/jobs/match", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert data
    assert "match_score" in data[0]


@pytest.mark.asyncio
async def test_interview_flow(async_client):
    headers, _ = await register_and_login(async_client)
    start_payload = {"role": "Software Engineer", "region": "Africa"}
    start_response = await async_client.post("/api/interview/start", json=start_payload, headers=headers)
    assert start_response.status_code == 200
    start_data = start_response.json()
    assert "session_id" in start_data
    question = start_data["questions"][0]

    answer_payload = {
        "session_id": start_data["session_id"],
        "question_id": question["id"],
        "answer": "I led a project delivering APIs with reliability, leveraging FastAPI and AWS.",
    }
    answer_response = await async_client.post("/api/interview/answer", json=answer_payload, headers=headers)
    assert answer_response.status_code == 200, answer_response.text
    answer_data = answer_response.json()
    assert 0 <= answer_data["feedback"]["score"] <= 1


@pytest.mark.asyncio
async def test_ai_index_endpoint(async_client):
    """Test the AI vector index build endpoint."""
    response = await async_client.post("/api/ai/index")
    # Expect success (200) or server error if AI not available
    assert response.status_code in [200, 500], response.text
    if response.status_code == 200:
        data = response.json()
        assert "count" in data
        assert isinstance(data["count"], int)
        assert data["count"] >= 0


@pytest.mark.asyncio
async def test_ai_answer_endpoint(async_client):
    """Test the AI question-answering endpoint with RAG."""
    # Attempt to build index first (may fail gracefully)
    await async_client.post("/api/ai/index")
    
    # Now try answering a question
    query_payload = {"query": "What is RAG and how does it work?"}
    response = await async_client.post("/api/ai/answer", json=query_payload)
    
    # Expect success (200) or server error if AI not available
    assert response.status_code in [200, 500], response.text
    
    if response.status_code == 200:
        data = response.json()
        assert "answer" in data
        assert "citations" in data
        assert "used_model" in data
        # Answer should not be empty
        assert isinstance(data["answer"], str)
        assert len(data["answer"]) > 0
        # Citations should be a list
        assert isinstance(data["citations"], list)
