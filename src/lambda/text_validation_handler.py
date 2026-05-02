from __future__ import annotations

import json
import re
from datetime import datetime, timezone

import boto3


MIN_QUALITY_SCORE = 0.70


def evaluate_text_quality(text: str) -> dict[str, bool]:
    return {
        "min_length": len(text) >= 10,
        "has_product_reference": bool(re.search(r"product|item|purchase|device|package", text, re.IGNORECASE)),
        "has_opinion": bool(
            re.search(r"like|love|hate|good|bad|great|terrible|excellent|poor|recommend", text, re.IGNORECASE)
        ),
        "no_profanity": not bool(re.search(r"badword1|badword2", text, re.IGNORECASE)),
        "has_structure": text.count(".") >= 1,
    }


def lambda_handler(event, context):
    s3_client = boto3.client("s3")
    cloudwatch = boto3.client("cloudwatch")

    record = event["Records"][0]["s3"]
    bucket = record["bucket"]["name"]
    key = record["object"]["key"]

    if not key.endswith((".txt", ".json")):
        return {"statusCode": 200, "body": json.dumps("Not a text review file")}

    response = s3_client.get_object(Bucket=bucket, Key=key)
    content = response["Body"].read().decode("utf-8")

    if key.endswith(".json"):
        payload = json.loads(content)
        text = payload.get("review_text", "")
    else:
        text = content

    checks = evaluate_text_quality(text)
    passed_checks = sum(1 for value in checks.values() if value)
    quality_score = passed_checks / len(checks)

    results = {
        "file_name": key,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "checks": checks,
        "quality_score": quality_score,
        "ready_for_processing": quality_score >= MIN_QUALITY_SCORE,
    }

    cloudwatch.put_metric_data(
        Namespace="CustomerFeedback/TextQuality",
        MetricData=[
            {
                "MetricName": "QualityScore",
                "Value": quality_score,
                "Unit": "None",
                "Dimensions": [{"Name": "Source", "Value": "TextReviews"}],
            }
        ],
    )

    validation_key = key.replace("raw-data", "validation-results").replace(".json", "_validation.json").replace(
        ".txt", "_validation.json"
    )
    s3_client.put_object(Bucket=bucket, Key=validation_key, Body=json.dumps(results), ContentType="application/json")
    return {"statusCode": 200, "body": json.dumps(results)}
