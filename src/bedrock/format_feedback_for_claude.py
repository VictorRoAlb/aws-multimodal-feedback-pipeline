from __future__ import annotations

import base64
import json
from pathlib import Path


def format_text_payload(processed_review: dict) -> dict:
    return {
        "anthropic_version": "bedrock-2023-05-31",
        "system": "You analyze customer feedback and produce concise, evidence-based business insights.",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Summarize the review, identify the main issue, extract the product component involved "
                            "and suggest the best next action for the support team.\n\n"
                            f"Review text: {processed_review['original_text']}\n"
                            f"Sentiment: {processed_review['sentiment']}\n"
                            f"Key phrases: {[item['Text'] for item in processed_review['key_phrases']]}"
                        ),
                    }
                ],
            }
        ],
    }


def format_multimodal_payload(processed_review: dict, processed_image: dict) -> dict:
    evidence_lines = [
        f"Review sentiment: {processed_review['sentiment']}",
        f"Review key phrases: {[item['Text'] for item in processed_review['key_phrases']]}",
        f"OCR text: {processed_image['extracted_text']}",
        f"Image labels: {[item['Name'] for item in processed_image['labels']]}",
    ]
    return {
        "anthropic_version": "bedrock-2023-05-31",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Analyze this multimodal customer-feedback package and prioritize the next support action."},
                    {"type": "text", "text": "\n".join(evidence_lines)},
                ],
            }
        ],
    }


def save_examples(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    review = json.loads((output_dir.parent / "processed-data" / "review_001_processed.json").read_text(encoding="utf-8"))
    image = json.loads((output_dir.parent / "processed-data" / "image_001_processed.json").read_text(encoding="utf-8"))
    (output_dir / "claude_text_request.json").write_text(json.dumps(format_text_payload(review), indent=2), encoding="utf-8")
    (output_dir / "claude_multimodal_request.json").write_text(
        json.dumps(format_multimodal_payload(review, image), indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    save_examples(Path(__file__).resolve().parents[2] / "examples")
