import argparse
import csv
from pathlib import Path

from classifier import TicketClassifier
from models import Ticket, TriageResult
from router import route_ticket


# -------------------------------------------------
# PROCESS ONE TICKET
# -------------------------------------------------

def process_ticket(
    classifier: TicketClassifier,
    ticket: Ticket,
) -> TriageResult:
    """
    Classify and route one ticket.
    """

    classification = classifier.classify(ticket)

    result = route_ticket(
        ticket,
        classification,
    )

    return result


# -------------------------------------------------
# DISPLAY RESULT
# -------------------------------------------------

def display_result(result: TriageResult) -> None:
    """
    Print result neatly in the terminal.
    """

    print("\n" + "=" * 55)

    print("        AI SUPPORT TICKET TRIAGE RESULT")

    print("=" * 55)

    if result.ticket_id:
        print(f"Ticket ID     : {result.ticket_id}")

    print(f"Subject       : {result.subject}")
    print(f"Category      : {result.category}")
    print(f"Urgency       : {result.urgency}")

    print(
        f"Confidence    : "
        f"{result.confidence:.2f}"
    )

    print(f"Route To      : {result.route_to}")

    print(
        f"Human Review  : "
        f"{'Yes' if result.human_review else 'No'}"
    )

    print(
        f"Review Status : "
        f"{result.review_status}"
    )

    print(f"Reason        : {result.reason}")

    print("=" * 55 + "\n")


# -------------------------------------------------
# INTERACTIVE MODE
# -------------------------------------------------

def interactive_mode(
    classifier: TicketClassifier,
) -> None:
    """
    Allow user to repeatedly enter tickets.
    """

    print("\nAI Support Ticket Triage Agent")
    print("-------------------------------")

    print(
        "Enter a ticket subject.\n"
        "Type 'quit' to exit.\n"
    )

    while True:

        subject = input(
            "Ticket subject: "
        ).strip()

        if subject.lower() in {
            "quit",
            "exit",
            "q",
        }:
            print("\nGoodbye.")
            break

        body = input(
            "Ticket body: "
        ).strip()

        try:

            ticket = Ticket(
                subject=subject,
                body=body,
            )

            result = process_ticket(
                classifier,
                ticket,
            )

            display_result(result)

        except Exception as error:

            print(
                f"\nError: {error}\n"
            )


# -------------------------------------------------
# SINGLE TICKET MODE
# -------------------------------------------------

def single_ticket_mode(
    classifier: TicketClassifier,
    subject: str,
    body: str,
) -> None:

    ticket = Ticket(
        subject=subject,
        body=body,
    )

    result = process_ticket(
        classifier,
        ticket,
    )

    display_result(result)


# -------------------------------------------------
# BATCH MODE
# -------------------------------------------------

def batch_mode(
    classifier: TicketClassifier,
    input_file: str,
    output_file: str,
) -> None:
    """
    Process tickets from a CSV file.
    """

    input_path = Path(input_file)
    output_path = Path(output_file)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    results = []


    # -------------------------------------------------
    # READ CSV
    # -------------------------------------------------

    with input_path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {
            "subject",
            "body",
        }

        if not reader.fieldnames:
            raise ValueError(
                "CSV file has no header."
            )

        if not required_columns.issubset(
            set(reader.fieldnames)
        ):
            raise ValueError(
                "CSV must contain 'subject' "
                "and 'body' columns."
            )

        print("\nProcessing tickets...\n")

        for index, row in enumerate(
            reader,
            start=1,
        ):

            subject = (
                row.get("subject") or ""
            ).strip()

            body = (
                row.get("body") or ""
            ).strip()

            ticket_id = (
                row.get("id")
                or row.get("ticket_id")
                or str(index)
            )

            if not subject or not body:

                print(
                    f"Skipping ticket "
                    f"{ticket_id}: "
                    f"missing subject/body."
                )

                continue

            try:

                ticket = Ticket(
                    ticket_id=ticket_id,
                    subject=subject,
                    body=body,
                )

                result = process_ticket(
                    classifier,
                    ticket,
                )

                results.append(
                    {
                        "id":
                            ticket.ticket_id,

                        "subject":
                            ticket.subject,

                        "body":
                            ticket.body,

                        "category":
                            result.category,

                        "urgency":
                            result.urgency,

                        "confidence":
                            round(
                                result.confidence,
                                2,
                            ),

                        "route_to":
                            result.route_to,

                        "human_review":
                            result.human_review,

                        "review_status":
                            result.review_status,

                        "reason":
                            result.reason,
                    }
                )

                print(
                    f"[{index}] "
                    f"{ticket.subject} "
                    f"-> {result.category} "
                    f"-> {result.route_to}"
                )

            except Exception as error:

                print(
                    f"Ticket {ticket_id} failed: "
                    f"{error}"
                )


    # -------------------------------------------------
    # WRITE OUTPUT CSV
    # -------------------------------------------------

    if not results:

        print(
            "\nNo tickets were processed."
        )

        return

    fieldnames = [
        "id",
        "subject",
        "body",
        "category",
        "urgency",
        "confidence",
        "route_to",
        "human_review",
        "review_status",
        "reason",
    ]

    with output_path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        writer.writerows(results)


    print(
        f"\nProcessed "
        f"{len(results)} tickets."
    )

    print(
        f"Results saved to: "
        f"{output_path}\n"
    )


# -------------------------------------------------
# COMMAND LINE ARGUMENTS
# -------------------------------------------------

def create_parser() -> argparse.ArgumentParser:

    parser = argparse.ArgumentParser(
        description=(
            "AI Support Ticket "
            "Triage Agent"
        )
    )

    parser.add_argument(
        "--subject",
        type=str,
        help="Ticket subject",
    )

    parser.add_argument(
        "--body",
        type=str,
        help="Ticket body",
    )

    parser.add_argument(
        "--file",
        type=str,
        help="CSV file containing tickets",
    )

    parser.add_argument(
        "--output",
        type=str,
        default=(
            "data/"
            "classified_tickets.csv"
        ),
        help=(
            "Output CSV path "
            "for batch mode"
        ),
    )

    return parser


# -------------------------------------------------
# MAIN
# -------------------------------------------------

def main() -> None:

    parser = create_parser()

    args = parser.parse_args()

    try:

        classifier = TicketClassifier()

        # -----------------------------------------
        # BATCH MODE
        # -----------------------------------------

        if args.file:

            batch_mode(
                classifier,
                args.file,
                args.output,
            )

            return


        # -----------------------------------------
        # SINGLE COMMAND MODE
        # -----------------------------------------

        if args.subject or args.body:

            if not (
                args.subject
                and args.body
            ):

                parser.error(
                    "--subject and --body "
                    "must be used together."
                )

            single_ticket_mode(
                classifier,
                args.subject,
                args.body,
            )

            return


        # -----------------------------------------
        # INTERACTIVE MODE
        # -----------------------------------------

        interactive_mode(
            classifier
        )

    except Exception as error:

        print(
            f"\nApplication error: "
            f"{error}\n"
        )


if __name__ == "__main__":
    main()