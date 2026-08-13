import json

from groq import Groq

from config import GROQ_API_KEY, MODEL_NAME
from models import Ticket, TriageClassification


# -------------------------------------------------
# SYSTEM PROMPT
# -------------------------------------------------

SYSTEM_PROMPT = """
You are an AI customer support ticket triage agent.

Your job is to analyze incoming customer support tickets.

For every ticket, determine:

1. Category
2. Urgency
3. Confidence score
4. A short reason for the decision

You must use one of these categories:

- Billing
- Technical
- Account
- Product
- Shipping
- Other


CATEGORY DEFINITIONS:

Billing:
Payments, charges, refunds, invoices, subscriptions,
billing failures, duplicate payments or payment disputes.

Technical:
Application errors, crashes, bugs, outages,
software failures, API errors or technical problems.

Account:
Login problems, password resets, account access,
account security or profile-related issues.

Product:
Questions or problems involving a product,
product features, product functionality or product quality.

Shipping:
Delivery status, missing packages, delayed deliveries,
tracking or logistics problems.

Other:
Anything that cannot confidently be placed
into the categories above.


URGENCY LEVELS:

Low:
General questions or non-time-sensitive requests.

Medium:
Problems that affect normal use but are not severe.

High:
Serious problems such as payment failures,
major functionality problems or significant customer impact.

Critical:
Security incidents, major outages, data loss,
unauthorized account access or situations requiring
immediate attention.


CONFIDENCE:

Return a confidence score between 0.0 and 1.0.

Examples:

0.90 - 1.00:
Very clear classification.

0.75 - 0.89:
Fairly clear classification.

0.60 - 0.74:
Some uncertainty exists.

Below 0.60:
The ticket is ambiguous or lacks enough information.


RULES:

- Do not invent information.
- Base your decision only on the ticket.
- Use "Other" when no category clearly fits.
- Keep the reason concise.
"""


# -------------------------------------------------
# JSON SCHEMA
# -------------------------------------------------

TRIAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": [
                "Billing",
                "Technical",
                "Account",
                "Product",
                "Shipping",
                "Other",
            ],
        },
        "urgency": {
            "type": "string",
            "enum": [
                "Low",
                "Medium",
                "High",
                "Critical",
            ],
        },
        "confidence": {
            "type": "number",
        },
        "reason": {
            "type": "string",
        },
    },
    "required": [
        "category",
        "urgency",
        "confidence",
        "reason",
    ],
    "additionalProperties": False,
}


# -------------------------------------------------
# CLASSIFIER
# -------------------------------------------------

class TicketClassifier:
    """
    Uses Groq + GPT-OSS 20B to classify support tickets.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str = MODEL_NAME,
    ):

        key = api_key or GROQ_API_KEY

        if not key:
            raise RuntimeError(
                "GROQ_API_KEY was not found.\n"
                "Create a .env file and add:\n"
                "GROQ_API_KEY=your_api_key_here"
            )

        self.client = Groq(api_key=key)
        self.model = model

    def classify(
        self,
        ticket: Ticket,
    ) -> TriageClassification:
        """
        Send a ticket to Groq and return structured classification.
        """

        user_message = f"""
Analyze the following support ticket.

TICKET SUBJECT:
{ticket.subject}

TICKET BODY:
{ticket.body}
"""

        try:

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": user_message,
                    },
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "support_ticket_triage",
                        "strict": True,
                        "schema": TRIAGE_SCHEMA,
                    },
                },
            )

            content = response.choices[0].message.content

            if not content:
                raise RuntimeError(
                    "Groq returned an empty response."
                )

            data = json.loads(content)

            classification = (
                TriageClassification.model_validate(data)
            )

            return classification

        except json.JSONDecodeError as error:
            raise RuntimeError(
                "Groq returned invalid JSON."
            ) from error

        except Exception as error:
            raise RuntimeError(
                f"Ticket classification failed: {error}"
            ) from error