from fastapi import APIRouter

from app.models.schemas import TicketCreate, Ticket
from app.services.classifier import classify_issue

router = APIRouter(prefix="/tickets", tags=["Tickets"])

@router.post("/", response_model=list[Ticket], status_code=200)
def submit_ticket(ticket_in: TicketCreate):
    return classify_issue(ticket_in.issue)
