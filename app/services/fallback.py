import random

from app.models.enums import Category, Team, Priority, Confidence
from app.models.schemas import Ticket

def fallback_output(
     issue_text: str = "",
     reason: str = "Automated classification failed, routed to triage team for manual review.",
     ai_routing_time: float = 0.0,
) -> list[Ticket]:
    manual_routing_time = random.uniform(40, 60)
    ai_improvement_percent = ((manual_routing_time - ai_routing_time) / manual_routing_time) * 100

    return [
        Ticket(
            is_support_issue=True,
            rejection_reason="",
            issue_summary="Unclassified issue (automated classification failed).",
            category=Category.AMBIGUOUS_NEEDS_TRIAGE,
            priority=Priority.HIGH,
            assigned_team=Team.TRIAGE_TEAM,
            reasoning=reason,
            confidence=Confidence.LOW,
            issue_text=issue_text,
            ai_routing_time=ai_routing_time,
            manual_routing_time=manual_routing_time,
            ai_improvement_percent=ai_improvement_percent,
        )
    ]
