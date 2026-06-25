"""FastAPI application — thin HTTP layer that validates input, delegates to the
classifier, and serializes the response."""

from __future__ import annotations

import os

from fastapi import FastAPI

from . import __version__
from .classifier import classify
from .schemas import TicketRequest, TicketResponse

SERVICE_NAME = os.getenv("SERVICE_NAME", "queuestorm")

app = FastAPI(
    title="QueueStorm Ticket Sorter",
    version=__version__,
    description="Classifies a single CRM ticket into case type, severity, department, and a summary.",
)


@app.get("/health")
def health() -> dict:
    """Liveness probe (spec §1)."""
    return {"status": "ok", "service": SERVICE_NAME, "version": __version__}


@app.post("/sort-ticket", response_model=TicketResponse)
def sort_ticket(ticket: TicketRequest) -> TicketResponse:
    """Classify one CRM ticket and return the structured response (spec §1–§3)."""
    result = classify(ticket.message, channel=ticket.channel, locale=ticket.locale)
    return TicketResponse(ticket_id=ticket.ticket_id, **result)
