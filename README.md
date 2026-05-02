# AWS Multimodal Feedback Pipeline

End-to-end customer feedback pipeline for validating, enriching and formatting multimodal business signals for foundation-model analysis on AWS.

This project was built around an AWS Generative AI Developer capstone-style exercise and turns the full prompt into a clean, reviewable implementation blueprint. The final workflow combines the services that fit the problem best:

- AWS Glue Data Quality for structured checks;
- AWS Lambda for event-driven orchestration and custom validation;
- Amazon Comprehend for sentiment, entities and key phrases;
- Amazon Textract and Amazon Rekognition for image-side extraction;
- Amazon Transcribe for call recordings;
- Amazon Bedrock for final model-facing formatting and downstream analysis.

## Project goal

Customer feedback rarely arrives in a single clean format. Reviews, product images, support calls and survey tables all carry signal, but each source needs a different preparation step before it can be used effectively by a foundation model.

This repository organizes that workflow into four layers:

1. `Validation`
2. `Multimodal processing`
3. `Formatting for FM inference`
4. `Quality-improvement feedback loop`

## Repository structure

- `src/glue/`
  Glue Data Quality ruleset creation for structured review data.
- `src/lambda/`
  Lambda handlers for text validation, review enrichment, image processing and audio processing.
- `src/processing/`
  Survey-processing logic and a SageMaker Processing launcher.
- `src/bedrock/`
  Formatting utilities for Claude-style requests in Amazon Bedrock.
- `src/monitoring/`
  CloudWatch dashboard and model-selection strategy helpers.
- `src/demo/`
  Figure-generation script used for the repository visuals and website preview.
- `examples/`
  Small synthetic payloads and example processed outputs that mirror the deployed schema.
- `configs/`
  Configuration assets such as a CloudWatch dashboard definition and a sample selection strategy.
- `figures/`
  Architecture and result-style visuals used in the README.

## Architecture at a glance

![Architecture overview](figures/aws_pipeline_architecture.png)

## What the pipeline does

### 1. Validation

- Glue Data Quality checks schema completeness, field patterns and length constraints for structured review records.
- A Lambda function performs lightweight semantic validation for text reviews:
  - minimum length;
  - product reference;
  - opinion-bearing language;
  - basic structure;
  - profanity screening.
- CloudWatch metrics track quality score and pass rate over time.

### 2. Multimodal processing

- `Text reviews`
  - entities;
  - sentiment;
  - key phrases.
- `Product images`
  - OCR extraction with Textract;
  - label detection with Rekognition;
  - backup text detection with Rekognition.
- `Customer service calls`
  - transcription with speaker separation;
  - sentiment and key-phrase extraction on the transcript.
- `Survey tables`
  - cleaning and rating standardization;
  - natural-language survey summaries;
  - lightweight aggregate statistics.

### 3. Formatting for foundation models

- unified Claude-ready payloads;
- conversation templates for follow-up analysis;
- multimodal message layout for text + image evidence;
- compact metadata fields that preserve traceability back to source records.

### 4. Monitoring and improvement

- data-quality metrics in CloudWatch;
- model-selection strategy based on latency and semantic quality;
- review loop to capture low-quality patterns and update normalization rules.

## Example visuals

![Quality monitoring summary](figures/aws_quality_monitoring_dashboard.png)

![Multimodal processing summary](figures/aws_multimodal_processing_summary.png)

## Included code

The repository includes deployment-oriented Python components for:

- Glue ruleset definition;
- Lambda validation and enrichment functions;
- SageMaker Processing for survey preparation;
- Bedrock formatting utilities;
- CloudWatch dashboard configuration;
- model selection and fallback logic.

## Example artifacts

The `examples/` folder contains synthetic records and example outputs so the project can be reviewed without having to keep cloud resources running continuously.

That includes:

- sample review payloads;
- sample survey rows;
- example processed JSON outputs;
- Claude-ready request formatting example.

## How to use this repository

1. Review `docs/architecture.md`
2. Read `docs/service_mapping.md`
3. Inspect the Lambda, processing and Bedrock-formatting scripts in `src/`
4. Open the synthetic examples in `examples/`
5. Regenerate the figures with:

```bash
python src/demo/generate_portfolio_figures.py
```

## Repository highlights

- clear split between validation, enrichment and FM formatting;
- event-driven Lambda handlers for text, image and audio inputs;
- Glue Data Quality and CloudWatch coverage for structured monitoring;
- Bedrock-ready request formatting for Claude-style downstream analysis;
- synthetic examples that mirror the deployed schema without requiring live resources.

## Cost and deployment note

The handlers, ruleset definitions and dashboard configuration are structured so the project can be deployed service by service. For portfolio purposes, the repository keeps the architecture, Python components and example artifacts together without requiring live AWS resources to stay active.

## Data note

All example inputs and outputs in this repository are synthetic and created only to document the workflow.
