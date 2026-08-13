from config import AUTO_ROUTE_THRESHOLD, HUMAN_REVIEW_THRESHOLD

from models import (
    Ticket,
    TriageClassification,
    TriageResult,
)


ROUTING_TABLE = {
    "Billing": "Finance & Billing Team",
    "Technical": "Technical Support Team",
    "Account": "Account Support Team",
    "Product": "Product Support Team",
    "Shipping": "Logistics Team",
    "Other": "General Support Team",
}


def route_ticket(
    ticket: Ticket,
    classification: TriageClassification,
) -> TriageResult:

    confidence = classification.confidence
    category = classification.category

    normal_team = ROUTING_TABLE[category]

    if confidence < HUMAN_REVIEW_THRESHOLD:
        route_to = "Human Review Queue"
        review_status = "HUMAN_REVIEW"
        human_review = True

    elif confidence < AUTO_ROUTE_THRESHOLD:
        route_to = normal_team
        review_status = "ROUTE_AND_REVIEW"
        human_review = True

    else:
        route_to = normal_team
        review_status = "AUTO_ROUTE"
        human_review = False

    return TriageResult(
        ticket_id=ticket.ticket_id,
        subject=ticket.subject,
        category=classification.category,
        urgency=classification.urgency,
        confidence=classification.confidence,
        reason=classification.reason,
        route_to=route_to,
        review_status=review_status,
        human_review=human_review,
    )