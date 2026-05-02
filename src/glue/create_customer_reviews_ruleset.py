from __future__ import annotations

import boto3


RULESET_NAME = "customer_reviews_ruleset"


def build_ruleset() -> str:
    return "\n".join(
        [
            'Rules = [',
            '  IsComplete "review_text"',
            '  IsComplete "product_id"',
            '  IsComplete "customer_id"',
            '  ColumnValuesMatchPattern "review_text" ".{10,}"',
            '  ColumnValuesMatchPattern "rating" "^[1-5]$"',
            '  ColumnValuesMatchPattern "review_date" "\\\\d{4}-\\\\d{2}-\\\\d{2}"',
            '  ColumnLength "review_text" between 10 and 5000',
            ']',
        ]
    )


def main() -> None:
    client = boto3.client("glue")
    response = client.create_data_quality_ruleset(
        Name=RULESET_NAME,
        Description="Data quality rules for customer review records",
        Ruleset=build_ruleset(),
        Tags={"Project": "CustomerFeedbackAnalysis"},
    )
    print(response["Name"])


if __name__ == "__main__":
    main()
