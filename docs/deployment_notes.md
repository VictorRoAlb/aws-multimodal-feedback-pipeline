# Deployment notes

## Bucket layout

Recommended prefixes:

- `raw-data/text-reviews/`
- `raw-data/product-images/`
- `raw-data/calls/`
- `raw-data/surveys/`
- `validation-results/`
- `processed-data/`
- `bedrock-ready/`

## Suggested deployment order

1. Create the S3 bucket and prefixes.
2. Create the Glue database and crawler.
3. Create the Glue Data Quality ruleset.
4. Deploy the text-validation Lambda and attach the S3 trigger.
5. Deploy the text/image/audio processing Lambdas.
6. Configure the SageMaker Processing job for surveys.
7. Deploy the Bedrock-formatting Lambda.
8. Create the CloudWatch dashboard.

## Cost control

This challenge touches multiple managed services, so a few guardrails matter:

- use a dedicated project bucket;
- limit sample volumes while testing;
- set billing alerts;
- clean up transcription jobs and intermediate artifacts;
- stop using processing instances once outputs have been collected.
