# Architecture

## Pipeline layers

### 1. Raw ingestion

The pipeline expects four input families in S3:

- text reviews;
- product images;
- customer-service call recordings;
- survey CSV files.

Each family lands in a raw prefix and triggers a specific validation or processing path.

### 2. Validation layer

- `Glue Data Quality`
  Structured checks for review tables and survey datasets.
- `Lambda text validation`
  Semantic and structural checks that go beyond schema validation.
- `CloudWatch`
  Storage of quality metrics and dashboards.

### 3. Processing layer

- `Comprehend`
  Sentiment, entities and key phrases.
- `Textract`
  OCR extraction from product images.
- `Rekognition`
  Complementary labels and text detection on images.
- `Transcribe`
  Call-to-text conversion with speaker labels.
- `SageMaker Processing`
  Batch preparation of survey tables and natural-language summaries.

### 4. Foundation-model layer

- `Bedrock formatting`
  Normalized payloads prepared for Claude-style analysis.
- `Conversation templates`
  Consistent prompt wrappers for review synthesis, escalation triage and issue clustering.

### 5. Improvement loop

Model responses can be mined for recurring data problems:

- missing identifiers;
- unclear comments;
- OCR noise;
- transcript fragments;
- weak metadata enrichment.

Those signals can be routed back into:

- validation thresholds;
- normalization rules;
- source-specific prompts.
