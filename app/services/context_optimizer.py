from typing import Any

ALLOWED_ISSUE_FIELDS = ("number", "title", "state", "labels", "created_at", "updated_at", "html_url", "body")

def compact_issue(issue: dict[str, Any], body_limit: int = 600) -> dict[str, Any]:
    compact = {key: issue[key] for key in ALLOWED_ISSUE_FIELDS if issue.get(key) is not None}
    if isinstance(compact.get("body"), str):
        compact["body"] = compact["body"][:body_limit]
    return compact

def compact_issues(issues: list[dict[str, Any]], body_limit: int = 600):
    return [compact_issue(issue, body_limit) for issue in issues]
