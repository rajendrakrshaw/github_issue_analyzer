from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.domain import Issue
from app.models.schemas import (
    ScanRequest,
    ScanResponse,
    AnalyzeRequest
)
from app.services.github import fetch_issues
from app.services.llm import analyze_issues_stream

router = APIRouter()


@router.post("/scan", response_model=ScanResponse)
async def scan_repo(
    request: ScanRequest,
    db: Session = Depends(get_db)
):
    try:
        fetched_issues = await fetch_issues(request.repo)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    count = 0
    for item in fetched_issues:
        issue = db.query(Issue).filter(
            Issue.github_id == item["github_id"]
        ).first()

        if issue:
            issue.title = item["title"]
            issue.body = item["body"]
            issue.html_url = item["html_url"]
            issue.created_at = item["created_at"]
            issue.repo = request.repo
        else:
            db.add(Issue(
                repo=request.repo,
                github_id=item["github_id"],
                title=item["title"],
                body=item["body"],
                html_url=item["html_url"],
                created_at=item["created_at"]
            ))

        count += 1

    db.commit()

    return ScanResponse(
        repo=request.repo,
        issues_fetched=count,
        cached_successfully=True
    )


@router.post("/analyze")
async def analyze_repo(
    request: AnalyzeRequest,
    db: Session = Depends(get_db)
):
    issues = db.query(Issue).filter(
        Issue.repo == request.repo
    ).all()

    if not issues:
        return {
            "analysis": "No issues found in cache. Please scan first."
        }

    issues_data = [
        {
            "github_id": i.github_id,
            "title": i.title,
            "body": i.body,
            "html_url": i.html_url,
            "created_at": i.created_at
        }
        for i in issues
    ]

    return StreamingResponse(
        analyze_issues_stream(issues_data, request.prompt),
        media_type="text/plain"
    )
