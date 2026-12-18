import uuid

from datetime import datetime, timezone
from pydantic import BaseModel, Field

from app.models.enums import Category, Team, Priority, Confidence

class TicketCreate(BaseModel):
    issue: str= Field(
        ...,
        min_length=1, 
        max_length=2000, 
        description="issue text entered by user"
        )

class SubTicket(BaseModel):
    ticket_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    issue_summary: str = Field(
        ...,
        min_length=1,
        max_length=300
        )
    category:Category
    priority:Priority
    assigned_team:Team
    reasoning:str = Field(
        ...,
        min_length=1,
        max_length=500)
    confidence: Confidence
    is_support_issue: bool
    rejection_reason: str = Field("", max_length=300)

class LLMoutput(BaseModel):
    tickets: list[SubTicket] = Field(default_factory=list)

class Ticket(SubTicket):
    issue_text: str = Field(
        ...,
        description="Original issue text submitted by the user that this ticket was created from"
        )
    ai_routing_time: float = Field(
        ...,
        description="Time taken by AI to route this ticket, in seconds"
        )
    manual_routing_time: float = Field(
        ...,
        description="Estimated time a human would take to manually route this ticket, in seconds"
        )
    ai_improvement_percent: float = Field(
        ...,
        description="Percent by which AI routing time is faster than manual routing time"
        )
