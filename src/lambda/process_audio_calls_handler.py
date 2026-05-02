from __future__ import annotations

import json
import os
import time
import uuid

import boto3


POLL_SECONDS = 5


def lambda_handler(event, context):
    s3_client = boto3.client("s3")
    transcribe = boto3.client("transcribe")
    comprehend = boto3.client("comprehend")

    record = event["Records"][0]["s3"]
    bucket = record["bucket"]["name"]
    key = record["object"]["key"]

    if not key.lower().endswith((".mp3", ".wav", ".flac")):
        return {"statusCode": 200, "body": json.dumps("Not an audio file")}

    job_name = f"feedback-transcribe-{uuid.uuid4()}"
    output_key = key.replace("raw-data", "transcriptions").replace(os.path.splitext(key)[1], ".json")

    transcribe.start_transcription_job(
        TranscriptionJobName=job_name,
        Media={"MediaFileUri": f"s3://{bucket}/{key}"},
        MediaFormat=os.path.splitext(key)[1][1:],
        LanguageCode="en-US",
        OutputBucketName=bucket,
        OutputKey=output_key,
        Settings={"ShowSpeakerLabels": True, "MaxSpeakerLabels": 2},
    )

    while True:
        status = transcribe.get_transcription_job(TranscriptionJobName=job_name)["TranscriptionJob"]
        if status["TranscriptionJobStatus"] in {"COMPLETED", "FAILED"}:
            break
        time.sleep(POLL_SECONDS)

    if status["TranscriptionJobStatus"] == "FAILED":
        return {"statusCode": 500, "body": json.dumps(status.get("FailureReason", "Transcription failed"))}

    transcription = json.loads(s3_client.get_object(Bucket=bucket, Key=output_key)["Body"].read().decode("utf-8"))
    transcript = transcription["results"]["transcripts"][0]["transcript"]
    sentiment = comprehend.detect_sentiment(Text=transcript, LanguageCode="en")
    key_phrases = comprehend.detect_key_phrases(Text=transcript, LanguageCode="en")["KeyPhrases"]

    processed_call = {
        "audio_key": key,
        "transcript": transcript,
        "speakers": transcription["results"].get("speaker_labels", {}).get("segments", []),
        "sentiment": sentiment["Sentiment"],
        "sentiment_scores": sentiment["SentimentScore"],
        "key_phrases": key_phrases,
        "metadata": {"call_id": os.path.basename(key).split(".")[0], "media_format": status["MediaFormat"]},
    }

    processed_key = key.replace("raw-data", "processed-data").replace(os.path.splitext(key)[1], "_processed.json")
    s3_client.put_object(Bucket=bucket, Key=processed_key, Body=json.dumps(processed_call), ContentType="application/json")
    return {"statusCode": 200, "body": json.dumps("Successfully processed audio")}
