from app.services.context_optimizer import compact_issues

def test_compact_issue_removes_irrelevant_fields_and_truncates_body():
    items = compact_issues([{
        "number": 7,
        "title": "Bug",
        "state": "open",
        "body": "x" * 900,
        "large_unused_payload": {"noise": True}
    }])
    assert len(items) == 1
    assert len(items[0]["body"]) == 600
    assert "large_unused_payload" not in items[0]
