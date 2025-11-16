from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

import io
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from ..api.deps import get_current_user
from ..db.session import get_db
from ..models import User, UserSettings as UserSettingsModel
from ..schemas.resume import ResumeAnalyzeResponse, ResumeDesignPreview
from ..services.resume_service import (
    build_enhanced_resume_document,
    build_resume_design_preview,
    build_resume_analysis,
    persist_resume_analysis,
    render_enhanced_resume_pdf,
)
from ..utils.text import extract_text_from_bytes

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/analyze", response_model=ResumeAnalyzeResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> ResumeAnalyzeResponse:
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file uploaded")

    text, _ = extract_text_from_bytes(file.filename or "resume.txt", contents)
    if not text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to read file contents")

    (
        score,
        detected,
        organization_notes,
        tips,
        highlights,
        risk_flags,
        rewritten,
        excerpt,
    ) = await build_resume_analysis(text)

    settings_record = await session.scalar(
        select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
    )
    store_history = bool(settings_record and settings_record.store_resume_history)

    if store_history:
        await persist_resume_analysis(
            session=session,
            user=current_user,
            filename=file.filename,
            score=score,
            detected_skills=detected,
            tips=tips,
            rewritten_summary=rewritten,
            excerpt=excerpt,
        )
        await session.commit()

    return ResumeAnalyzeResponse(
        score=score,
        detected_skills=detected,
        organization_notes=organization_notes,
        improvement_tips=tips,
        notable_highlights=highlights,
        risk_flags=risk_flags,
        rewritten_summary=rewritten,
        extracted_text_excerpt=excerpt,
    )


@router.post("/enhance")
async def enhance_resume(
    file: UploadFile = File(...),
    style: str = Form("global"),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file uploaded")

    text, _ = extract_text_from_bytes(file.filename or "resume.txt", contents)
    if not text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to read file contents")

    document = await build_enhanced_resume_document(text, style=style)
    try:
        pdf_bytes = render_enhanced_resume_pdf(document, style=style)
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc

    filename = Path(file.filename or "resume").stem + "_enhanced.pdf"
    buffer = io.BytesIO(pdf_bytes)
    buffer.seek(0)

    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(buffer, media_type="application/pdf", headers=headers)


@router.post("/design-preview", response_model=ResumeDesignPreview)
async def resume_design_preview(
    file: UploadFile = File(...),
    style: str = Form("global"),
    current_user: User = Depends(get_current_user),
) -> ResumeDesignPreview:
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file uploaded")

    text, _ = extract_text_from_bytes(file.filename or "resume.txt", contents)
    if not text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to read file contents")

    preview = await build_resume_design_preview(text, style=style)
    return preview
