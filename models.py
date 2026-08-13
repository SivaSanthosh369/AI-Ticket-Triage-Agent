from typing import Literal

from pydantic import BaseModel, Field, field_validator


Category = Literal[
    "Billing",
    "Technical",
    "Account",
    "Product",
    "Shipping",
    "Other",
]

Urgency = Literal[
    "Low",
    "Medium",
    "High",
    "Critical",
]

ReviewStatus = Literal[
    "AUTO_ROUTE",
    "ROUTE_AND_REVIEW",
    "HUMAN_REVIEW",
]


class Ticket(BaseModel):
    ticket_id: str = ""
    subject: str
    body: str

    @field_validator("subject", "body")
    @classmethod
    def text_must_not_be_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Ticket subject and body cannot be empty.")

        return value


class TriageClassification(BaseModel):
    category: Category
    urgency: Urgency

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    reason: str


class TriageResult(BaseModel):
    ticket_id: str
    subject: str

    category: Category
    urgency: Urgency

    confidence: float
    reason: str

    route_to: str
    review_status: ReviewStatus
    human_review: bool