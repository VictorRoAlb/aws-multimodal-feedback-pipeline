from __future__ import annotations

import json
import os

import boto3


def lambda_handler(event, context):
    s3_client = boto3.client("s3")
    textract = boto3.client("textract")
    rekognition = boto3.client("rekognition")

    record = event["Records"][0]["s3"]
    bucket = record["bucket"]["name"]
    key = record["object"]["key"]

    if not key.lower().endswith((".png", ".jpg", ".jpeg")):
        return {"statusCode": 200, "body": json.dumps("Not an image file")}

    textract_response = textract.detect_document_text(Document={"S3Object": {"Bucket": bucket, "Name": key}})
    extracted_text = "\n".join(block["Text"] for block in textract_response["Blocks"] if block["BlockType"] == "LINE")

    labels = rekognition.detect_labels(
        Image={"S3Object": {"Bucket": bucket, "Name": key}},
        MaxLabels=10,
        MinConfidence=70,
    )["Labels"]
    detected_text = [
        text for text in rekognition.detect_text(Image={"S3Object": {"Bucket": bucket, "Name": key}})["TextDetections"]
        if text["Type"] == "LINE"
    ]

    processed_image = {
        "image_key": key,
        "extracted_text": extracted_text,
        "labels": labels,
        "detected_text": detected_text,
        "metadata": {"product_id": os.path.basename(key).split("_")[0] if "_" in os.path.basename(key) else ""},
    }

    processed_key = key.replace("raw-data", "processed-data").replace(os.path.splitext(key)[1], "_processed.json")
    s3_client.put_object(Bucket=bucket, Key=processed_key, Body=json.dumps(processed_image), ContentType="application/json")
    return {"statusCode": 200, "body": json.dumps("Successfully processed image")}
