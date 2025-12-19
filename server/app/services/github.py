import httpx
from typing import List, Dict, Any
from app.core.config import settings

async def fetch_issues(repo: str) -> List[Dict[str, Any]]:
    url = f"https://api.github.com/repos/{repo}/issues"
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    # Only add auth header if token is present and not the default placeholder
    if settings.GITHUB_TOKEN and settings.GITHUB_TOKEN.strip() and settings.GITHUB_TOKEN != "optional_github_token_here":
        headers["Authorization"] = f"token {settings.GITHUB_TOKEN}"
    
    issues = []
    page = 1
    per_page = 100
    
    async with httpx.AsyncClient() as client:
        while True:
            params = {"state": "open", "per_page": per_page, "page": page}
            response = await client.get(url, headers=headers, params=params)
            
            if response.status_code != 200:
                raise Exception(f"Failed to fetch issues: {response.status_code} - {response.text}")
            
            data = response.json()
            if not data:
                break
                
            for item in data:
                # GitHub API returns pull requests as issues too, filter them out
                if "pull_request" in item:
                    continue
                    
                issues.append({
                    "github_id": item["id"],
                    "title": item["title"],
                    "body": item.get("body", "") or "",
                    "html_url": item["html_url"],
                    "created_at": item["created_at"]
                })
            
            if len(data) < per_page:
                break
            page += 1
            
    return issues
