from langchain.tools import tool


@tool(
    "calculate_issue_priority",
    description=(
        "Calcula uma prioridade heurística para uma issue. "
        "Parâmetros: impact (critical/high/medium/low), "
        "urgency (immediate/soon/normal/low), "
        "affected_users (many/some/few/unknown) e "
        "workaround_available (booleano indicando se existe alternativa temporária)."
    ),
)
def calculate_issue_priority(
    impact: str,
    urgency: str,
    affected_users: str,
    workaround_available: bool,
) -> str:
    """Calcula a prioridade de uma issue usando impacto, urgência, alcance e workaround."""
    impact_points = {"critical": 4, "high": 3, "medium": 2, "low": 1}
    urgency_points = {"immediate": 4, "soon": 3, "normal": 2, "low": 1}
    users_points = {"many": 3, "some": 2, "few": 1, "unknown": 1}

    i = impact.lower().strip()
    u = urgency.lower().strip()
    a = affected_users.lower().strip()

    if i not in impact_points or u not in urgency_points or a not in users_points:
        return "Invalid input. Check the allowed values in the tool description."

    score = (
        impact_points[i]
        + urgency_points[u]
        + users_points[a]
        - int(workaround_available)
    )
    priority = (
        "P1 — critical"
        if score >= 9
        else "P2 — high"
        if score >= 7
        else "P3 — medium"
        if score >= 5
        else "P4 — low"
    )
    return (
        f"Priority: {priority}. Score: {score}/11. "
        "Heuristic only; validate assumptions with the issue owner."
    )
