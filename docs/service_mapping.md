# AWS service mapping

## Validation workflow

- `AWS Glue Data Quality`
  Best fit for structured customer-review and survey-table validation.
- `AWS Lambda`
  Best fit for lightweight custom checks on raw text reviews.
- `Amazon CloudWatch`
  Best fit for quality metrics, time-series monitoring and dashboarding.

## Multimodal processing

- `Amazon Comprehend`
  Sentiment, entity and key-phrase extraction from reviews and transcripts.
- `Amazon Textract`
  OCR extraction for product images or packaging screenshots.
- `Amazon Rekognition`
  Additional image labels and backup text detection.
- `Amazon Transcribe`
  Automatic speech recognition for support calls.
- `Amazon SageMaker Processing`
  Batch data transformation for survey tables.

## Formatting for FM inference

- `Amazon Bedrock`
  Final runtime target for Claude-ready inputs and dialog-style analysis.
- `AWS Lambda`
  Lightweight formatting and routing for processed artifacts.

## Practical answer pattern for the challenge

For the validation self-check:

- `AWS Glue Data Quality`
- `Amazon SageMaker Data Wrangler`

For the call-recording self-check:

- `Amazon S3 -> Amazon Transcribe -> Amazon Comprehend -> Amazon Bedrock`
