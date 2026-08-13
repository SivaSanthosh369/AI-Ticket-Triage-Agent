from models import Ticket, TriageClassification
from router import route_ticket


def create_ticket():
    return Ticket(
        ticket_id="TEST-001",
        subject="Test ticket",
        body="This is a test ticket.",
    )


def test_high_confidence_auto_routes():
    ticket = create_ticket()

    classification = TriageClassification(
        category="Billing",
        urgency="High",
        confidence=0.95,
        reason="Payment problem.",
    )

    result = route_ticket(ticket, classification)

    assert result.route_to == "Finance & Billing Team"
    assert result.review_status == "AUTO_ROUTE"
    assert result.human_review is False


def test_medium_confidence_routes_and_reviews():
    ticket = create_ticket()

    classification = TriageClassification(
        category="Technical",
        urgency="Medium",
        confidence=0.68,
        reason="Possible technical issue.",
    )

    result = route_ticket(ticket, classification)

    assert result.route_to == "Technical Support Team"
    assert result.review_status == "ROUTE_AND_REVIEW"
    assert result.human_review is True


def test_low_confidence_goes_to_human():
    ticket = create_ticket()

    classification = TriageClassification(
        category="Other",
        urgency="Low",
        confidence=0.40,
        reason="The ticket is ambiguous.",
    )

    result = route_ticket(ticket, classification)

    assert result.route_to == "Human Review Queue"
    assert result.review_status == "HUMAN_REVIEW"
    assert result.human_review is True


def test_account_category_routes_correctly():
    ticket = create_ticket()

    classification = TriageClassification(
        category="Account",
        urgency="Medium",
        confidence=0.90,
        reason="Login problem.",
    )

    result = route_ticket(ticket, classification)

    assert result.route_to == "Account Support Team"