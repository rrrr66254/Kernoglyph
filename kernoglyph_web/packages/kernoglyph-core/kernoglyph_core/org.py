from __future__ import annotations

from .models import AgentCard

TEAM_DEF = {
    "Marketing": ["Marketing Lead", "Market Researcher", "Growth Strategist", "Copywriter"],
    "PM": ["PM Lead", "Requirements Analyst", "Scope Manager", "Metrics Analyst"],
    "Design": ["Design Lead", "UX Designer", "UI Designer", "Design Systems Engineer"],
    "FE": ["FE Lead", "App Shell Engineer", "Feature Engineer", "Integration Engineer"],
    "BE": ["BE Lead", "API Engineer", "Data Engineer", "Auth & Permissions Engineer"],
    "QA": ["QA Lead", "Automation Engineer", "E2E Tester", "Security/Performance Tester"],
    "DevOps": ["DevOps Lead", "CI/CD Engineer", "Infrastructure Engineer", "Release Engineer"],
    "Security": ["Security Lead", "AppSec Reviewer", "Privacy Reviewer", "Dependency Auditor"],
    "Release Eng": ["Release Lead", "Env Config Engineer", "Rollback Strategist", "Deployment Validator"],
    "Observability": ["Reliability Lead", "Logging Engineer", "Monitoring Engineer", "Failure Simulation Engineer"],
    "Docs": ["Docs Lead", "API Docs Writer", "Setup Guide Writer", "Troubleshooting Author"],
    "Customer Success": ["CS Lead", "Onboarding Specialist", "Docs Coordinator", "Support Playbooks Engineer"],
}


def build_agents_snapshot(mode: str) -> dict[str, list[AgentCard]]:
    rooms = {}
    for team, roles in TEAM_DEF.items():
        if mode == "fast" and team in {"Security", "Release Eng", "Observability", "Docs", "Customer Success"}:
            continue
        rooms[team] = [
            AgentCard(agent_id=f"{team}-{i}", name=role, team=team, role=role, room=team)
            for i, role in enumerate(roles)
        ]
    return rooms
