from __future__ import annotations

import json

import boto3


def lambda_handler(event, context):
    s3_client = boto3.client("s3")
    comprehend = boto3.client("comprehend")

    record = event["Records"][0]["s3"]
    bucket = record["bucket"]["name"]
    key = record["object"]["key"]

    if not key.endswith("_validation.json"):
        return {"statusCode": 200, "body": json.dumps("Not a validated review file")}

    validation = json.loads(s3_client.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8"))
    if validation["quality_score"] < 0.70:
        return {"statusCode": 200, "body": json.dumps("Quality score too low")}

    original_key = key.replace("validation-results", "raw-data").replace("_validation.json", ".json")
    review = json.loads(s3_client.get_object(Bucket=bucket, Key=original_key)["Body"].read().decode("utf-8"))
    text = review.get("review_text", "")

    entities = comprehend.detect_entities(Text=text, LanguageCode="en")["Entities"]
    sentiment = comprehend.detect_sentiment(Text=text, LanguageCode="en")
    key_phrases = comprehend.detect_key_phrases(Text=text, LanguageCode="en")["KeyPhrases"]

    processed_review = {
        "original_text": text,
        "entities": entities,
        "sentiment": sentiment["Sentiment"],
        "sentiment_scores": sentiment["SentimentScore"],
        "key_phrases": key_phrases,
        "metadata": {
            "product_id": review.get("product_id", ""),
            "customer_id": review.get("customer_id", ""),
            "review_date": review.get("review_date", ""),
        },
    }

    processed_key = key.replace("validation-results", "processed-data").replace("_validation.json", "_processed.json")
    s3_client.put_object(Bucket=bucket, Key=processed_key, Body=json.dumps(processed_review), ContentType="application/json")
    return {"statusCode": 200, "body": json.dumps("Successfully processed review")}
