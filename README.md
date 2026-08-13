# AI Support Ticket Triage Agent

An AI-powered support ticket triage agent built for the **24-Hour AI Agent Challenge**.

The agent accepts a customer support ticket, understands the issue using an LLM, classifies the ticket by category and urgency, assigns a confidence score, routes it to the appropriate support team, and flags uncertain cases for human review.

---

## Challenge Category

**Support Ticket Triage Agent — Intermediate**

### One-Line Definition

> My agent takes a customer support ticket containing a subject and body and produces a category, urgency level, confidence score, routing decision, and human-review decision.

---

# Features

* Accepts support ticket subject and body
* Uses an LLM for semantic ticket understanding
* Classifies tickets into predefined categories
* Detects urgency level
* Generates a confidence score
* Routes tickets to the correct support team
* Flags uncertain tickets for human review
* Supports interactive CLI mode
* Supports batch CSV processing
* Saves classified results to CSV
* Uses structured JSON output
* Includes deterministic routing logic
* Includes automated unit tests

---

# Supported Categories

The agent currently supports six ticket categories:

* Billing
* Technical
* Account
* Product
* Shipping
* Other

---

# Supported Urgency Levels

* Low
* Medium
* High
* Critical

---

# Architecture

```text
Customer Support Ticket
        |
        v
Input Validation
        |
        v
AI Classification
Groq + GPT-OSS 20B
        |
        v
Structured Result
        |
        +---- Category
        |
        +---- Urgency
        |
        +---- Confidence
        |
        +---- Reason
        |
        v
Deterministic Routing Engine
        |
        +---- AUTO_ROUTE
        |
        +---- ROUTE_AND_REVIEW
        |
        +---- HUMAN_REVIEW
        |
        v
Final Routing Decision
        |
        v
Terminal Output / CSV Output
```

---

# Technology Stack

* Python
* Groq API
* GPT-OSS 20B
* Pydantic
* Python Dotenv
* Pytest
* CSV
* Git / GitHub

---

# Project Structure

```text
ai-ticket-triage-agent/
│
├── data/
│   ├── sample_tickets.csv
│   └── classified_tickets.csv
│
├── examples/
│   └── sample_output.json
│
├── tests/
│   ├── __init__.py
│   └── test_router.py
│
├── app.py
├── classifier.py
├── config.py
├── models.py
├── router.py
│
├── .env
├── .env.example
├── .gitignore
│
├── requirements.txt
└── README.md
```

---

# How the Agent Works

The agent follows a simple AI-agent workflow:

```text
Input
  ↓
Understand
  ↓
Classify
  ↓
Decide
  ↓
Route
  ↓
Output
```

A customer submits a support ticket containing a subject and body.

The ticket is sent to the Groq-hosted language model.

The model analyzes the ticket and returns:

```json
{
  "category": "Billing",
  "urgency": "High",
  "confidence": 0.90,
  "reason": "Payment was deducted even though the order failed."
}
```

The Python routing engine then decides where the ticket should go.

---

# Routing Rules

```text
Billing
→ Finance & Billing Team

Technical
→ Technical Support Team

Account
→ Account Support Team

Product
→ Product Support Team

Shipping
→ Logistics Team

Other
→ General Support Team
```

The AI does **not** choose arbitrary teams.

The language model performs semantic understanding, while Python handles the final business-routing decision.

---

# Human Review Decision Boundary

The system uses confidence thresholds to prevent uncertain AI predictions from being automatically trusted.

```text
Confidence >= 0.75
        ↓
AUTO_ROUTE
```

The ticket is automatically routed to the appropriate team.

```text
Confidence 0.60 – 0.74
        ↓
ROUTE_AND_REVIEW
```

The ticket is routed but also flagged for human review.

```text
Confidence < 0.60
        ↓
HUMAN_REVIEW
```

The ticket is sent directly to the Human Review Queue.

---

# Installation

## 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Move into the project folder:

```bash
cd ai-ticket-triage-agent
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
```

Activate:

```bash
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Groq API Setup

Create a `.env` file in the root directory.

Add:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Do not commit your real API key.

The `.env` file is excluded using `.gitignore`.

An example configuration is provided in:

```text
.env.example
```

---

# Run the Agent

## Interactive Mode

Run:

```bash
python app.py
```

You will see:

```text
AI Support Ticket Triage Agent
-------------------------------

Enter a ticket subject.
Type 'quit' to exit.

Ticket subject:
```

Example:

```text
Ticket subject:
Payment deducted but order failed

Ticket body:
I paid Rs 2499 but the order failed and money was deducted.
```

Example output:

```text
=======================================================
        AI SUPPORT TICKET TRIAGE RESULT
=======================================================

Subject       : Payment deducted but order failed
Category      : Billing
Urgency       : High
Confidence    : 0.90
Route To      : Finance & Billing Team
Human Review  : No
Review Status : AUTO_ROUTE
Reason        : Payment deducted but order failed indicates a billing issue

=======================================================
```

---

# Run a Single Ticket from the Command Line

```bash
python app.py --subject "Payment failed" --body "Money was deducted but the order failed."
```

---

# Batch Ticket Processing

The agent can process multiple tickets from a CSV file.

Sample input file:

```text
data/sample_tickets.csv
```

Run:

```bash
python app.py --file data/sample_tickets.csv
```

Example terminal output:

```text
Processing tickets...

[1] Payment deducted but order failed
-> Billing
-> Finance & Billing Team

[2] Charged twice for subscription
-> Billing
-> Finance & Billing Team

[3] Application crashes when uploading PDF
-> Technical
-> Technical Support Team
```

The final results are saved to:

```text
data/classified_tickets.csv
```

---

# Sample Input CSV Format

```csv
id,subject,body
1,Payment deducted but order failed,"I paid Rs 2499 but the order failed and the money was deducted."
2,Cannot reset password,"The password reset link keeps showing an error."
3,Package delayed,"My package was supposed to arrive three days ago."
```

---

# Sample Classified Output

```csv
id,subject,category,urgency,confidence,route_to,human_review,review_status
1,Payment deducted but order failed,Billing,High,0.90,Finance & Billing Team,False,AUTO_ROUTE
2,Cannot reset password,Account,Medium,0.89,Account Support Team,False,AUTO_ROUTE
3,Package delayed,Shipping,Medium,0.92,Logistics Team,False,AUTO_ROUTE
```

---

# Testing

The routing system includes automated unit tests.

Run:

```bash
python -m pytest
```

Current result:

```text
4 passed
```

The tests verify:

* High-confidence automatic routing
* Medium-confidence route-and-review behavior
* Low-confidence human-review escalation
* Correct category-to-team routing

---

# Example Test Cases

## Billing Issue

### Input

```text
Subject:
Payment deducted but order failed

Body:
I paid Rs 2499 but the order failed and money was deducted.
```

### Expected Behavior

```text
Category:
Billing

Urgency:
High

Route:
Finance & Billing Team

Review:
AUTO_ROUTE
```

---

## Account Security Issue

### Input

```text
Subject:
Someone accessed my account

Body:
I received a login alert from another country and it was not me.
```

### Expected Behavior

```text
Category:
Account

Urgency:
Critical

Route:
Account Support Team
```

---

## Ambiguous Ticket

### Input

```text
Subject:
Need help

Body:
Something is wrong. I tried several times. Please help.
```

### Expected Behavior

The system should assign a lower confidence score and may route the ticket to:

```text
HUMAN_REVIEW
```

or:

```text
ROUTE_AND_REVIEW
```

depending on the model confidence.

---

# Design Decisions

## Why Use an LLM?

Traditional keyword-based support systems can fail when customers describe the same problem using different words.

For example:

```text
"My card was charged twice."
```

and:

```text
"I can see two transactions for the same subscription."
```

mean essentially the same thing.

An LLM provides semantic understanding and can identify these similarities without requiring a large manually labelled training dataset.

---

## Why Use GPT-OSS 20B?

The project uses:

```text
openai/gpt-oss-20b
```

through the Groq API.

The model was chosen because this task primarily requires:

* Text understanding
* Classification
* Structured output
* Fast inference
* Clear instruction following

A larger model would increase computational cost without necessarily providing proportional benefit for this relatively focused classification task.

---

# Structured Output

The LLM is required to return structured data containing:

```json
{
  "category": "Billing",
  "urgency": "High",
  "confidence": 0.90,
  "reason": "The customer reports a failed transaction where money was deducted."
}
```

Structured responses make the output easier to validate and integrate with Python.

---

# Why Deterministic Routing?

The AI handles language understanding.

Python handles business rules.

This separation prevents the language model from inventing routing destinations.

For example, after the model identifies:

```text
Category = Billing
```

the routing engine deterministically maps it to:

```text
Finance & Billing Team
```

This makes the system more predictable and easier to audit.

---

# Why Human Review?

AI systems can be uncertain.

Automatically routing low-confidence predictions could send customer issues to the wrong team.

The project therefore uses a confidence-based safety layer.

```text
High Confidence
→ Automatic routing

Medium Confidence
→ Route + Human review

Low Confidence
→ Human review
```

This keeps humans in the loop when the model is unsure.

---

# Tradeoffs

## LLM Confidence Is Not a True Probability

The confidence score returned by the LLM is self-reported.

For example:

```text
0.90
```

should not automatically be interpreted as a mathematically calibrated 90% probability of correctness.

A production system should evaluate the model against a labelled validation dataset and calibrate confidence thresholds using real performance data.

---

## Limited Category Taxonomy

The current system uses six categories to keep the project simple and explainable.

Real organizations may require categories such as:

* Security
* Refund
* Subscription
* Sales
* Compliance
* Enterprise Support

These could easily be added later.

---

## Static Routing Rules

Routing rules are currently defined directly in Python.

A production system could store routing policies in:

* A database
* Configuration file
* Admin dashboard

This would allow teams to change routing rules without modifying code.

---

# Limitations

* Requires an internet connection
* Requires a Groq API key
* AI classifications may occasionally be incorrect
* Confidence scores are not statistically calibrated
* Routing teams are currently static
* No authentication system is implemented
* No persistent ticket database is included
* No feedback-learning system is currently implemented

---

# Future Improvements

With more development time, the project could include:

* Web dashboard using Streamlit or React
* SQLite ticket database
* Ticket history
* Human feedback collection
* Confidence calibration
* Evaluation metrics
* Category accuracy calculation
* Urgency accuracy calculation
* SLA detection
* Multi-language ticket support
* Automatic email notifications
* Zendesk integration
* Freshdesk integration
* Jira integration
* Analytics dashboard
* Support-volume visualization
* Duplicate-ticket detection
* Similar-ticket retrieval
* Human-approved training dataset
* Continuous evaluation pipeline

---

# Key Engineering Principle

The project intentionally separates AI reasoning from business actions.

```text
LLM
↓
Understand the ticket

Python
↓
Control the routing decision
```

This keeps the system simple, auditable, and safer than allowing the language model to make unrestricted operational decisions.

---

# Challenge Deliverables

### Support Ticket Input

Implemented.

### Category Classification

Implemented.

### Urgency Classification

Implemented.

### Confidence Score

Implemented.

### Team Routing

Implemented.

### Human Review for Uncertain Cases

Implemented.

### Batch Ticket Processing

Implemented.

### Sample Support Tickets

Included in:

```text
data/sample_tickets.csv
```

### Classified Output

Generated in:

```text
data/classified_tickets.csv
```

### Decision Boundary Explanation

Documented in this README.

### Automated Tests

Implemented using Pytest.

Current test result:

```text
4 passed
```

---

# Author

Built as part of the **24-Hour AI Agent Challenge**.

---

# License

This project is created for educational and challenge purposes.
