from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "figures"
EXAMPLES = ROOT / "examples" / "processed-data"


def draw_box(ax, x, y, w, h, title, subtitle, facecolor, edgecolor="#213243"):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        linewidth=1.6,
        facecolor=facecolor,
        edgecolor=edgecolor,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2,
        y + h * 0.63,
        title,
        ha="center",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color="#102033",
    )
    ax.text(
        x + w / 2,
        y + h * 0.28,
        subtitle,
        ha="center",
        va="center",
        fontsize=9.2,
        color="#52647b",
    )


def draw_arrow(ax, start, end):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=16,
            linewidth=1.6,
            color="#4b6b89",
            connectionstyle="arc3,rad=0.0",
        )
    )


def build_architecture_figure() -> Path:
    fig, ax = plt.subplots(figsize=(14.2, 7.2), facecolor="white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.05, 0.62, 0.16, 0.18, "Raw feedback", "reviews | images | calls | surveys", "#e6f0f7")
    draw_box(ax, 0.29, 0.62, 0.16, 0.18, "Validation", "Glue DQ | Lambda checks", "#eef5e8")
    draw_box(ax, 0.53, 0.62, 0.16, 0.18, "Multimodal processing", "Comprehend | Textract | Transcribe", "#f6efe2")
    draw_box(ax, 0.77, 0.62, 0.16, 0.18, "FM-ready layer", "Claude prompts in Bedrock", "#e9e5f7")

    draw_box(ax, 0.29, 0.26, 0.16, 0.16, "Monitoring", "CloudWatch metrics", "#f2f6fa")
    draw_box(ax, 0.53, 0.26, 0.16, 0.16, "Survey processing", "SageMaker Processing", "#f7f2ea")
    draw_box(ax, 0.77, 0.26, 0.16, 0.16, "Improvement loop", "quality feedback from model outputs", "#edf4e7")

    draw_arrow(ax, (0.21, 0.71), (0.29, 0.71))
    draw_arrow(ax, (0.45, 0.71), (0.53, 0.71))
    draw_arrow(ax, (0.69, 0.71), (0.77, 0.71))
    draw_arrow(ax, (0.37, 0.62), (0.37, 0.42))
    draw_arrow(ax, (0.61, 0.62), (0.61, 0.42))
    draw_arrow(ax, (0.85, 0.62), (0.85, 0.42))
    draw_arrow(ax, (0.85, 0.26), (0.61, 0.26))
    draw_arrow(ax, (0.61, 0.26), (0.37, 0.26))

    ax.text(0.05, 0.90, "AWS multimodal customer-feedback pipeline", fontsize=19, fontweight="bold", color="#102033")
    ax.text(
        0.05,
        0.85,
        "Validation, enrichment and FM-ready formatting for customer reviews, product images, support calls and survey data.",
        fontsize=11.5,
        color="#52647b",
    )

    out_path = FIGURES / "aws_pipeline_architecture.png"
    fig.savefig(out_path, dpi=260, bbox_inches="tight")
    plt.close(fig)
    return out_path


def build_quality_dashboard() -> Path:
    days = np.arange(1, 8)
    quality_score = np.array([0.74, 0.77, 0.81, 0.79, 0.84, 0.86, 0.88])
    glue_pass = np.array([0.82, 0.84, 0.86, 0.88, 0.91, 0.92, 0.94])
    modality_coverage = {"Text": 126, "Image": 74, "Audio": 39, "Survey": 58}
    sentiment_mix = {"Positive": 44, "Mixed": 23, "Neutral": 19, "Negative": 14}

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 8.4), facecolor="white")

    axes[0, 0].plot(days, quality_score, marker="o", linewidth=2.4, color="#245a86")
    axes[0, 0].set_title("Custom text-validation quality score", fontsize=13, weight="bold")
    axes[0, 0].set_ylim(0.65, 0.92)
    axes[0, 0].grid(alpha=0.25, linestyle="--")

    axes[0, 1].plot(days, glue_pass, marker="o", linewidth=2.4, color="#5f8f66")
    axes[0, 1].set_title("Glue Data Quality pass rate", fontsize=13, weight="bold")
    axes[0, 1].set_ylim(0.75, 0.98)
    axes[0, 1].grid(alpha=0.25, linestyle="--")

    axes[1, 0].bar(modality_coverage.keys(), modality_coverage.values(), color=["#245a86", "#5f8f66", "#c8744a", "#7c60b8"])
    axes[1, 0].set_title("Validated items by modality", fontsize=13, weight="bold")
    axes[1, 0].grid(axis="y", alpha=0.25, linestyle="--")

    axes[1, 1].pie(
        sentiment_mix.values(),
        labels=sentiment_mix.keys(),
        autopct="%1.0f%%",
        startangle=90,
        colors=["#4ba3c7", "#f0c36d", "#9aa8b7", "#d46a6a"],
        textprops={"fontsize": 9},
    )
    axes[1, 1].set_title("Review sentiment mix", fontsize=13, weight="bold")

    fig.suptitle("Quality monitoring snapshot", fontsize=18, fontweight="bold", y=0.98)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.90, bottom=0.08, hspace=0.30, wspace=0.20)

    out_path = FIGURES / "aws_quality_monitoring_dashboard.png"
    fig.savefig(out_path, dpi=260, bbox_inches="tight")
    plt.close(fig)
    return out_path


def build_multimodal_summary() -> Path:
    review = json.loads((EXAMPLES / "review_001_processed.json").read_text(encoding="utf-8"))
    image = json.loads((EXAMPLES / "image_001_processed.json").read_text(encoding="utf-8"))
    call = json.loads((EXAMPLES / "call_001_processed.json").read_text(encoding="utf-8"))
    survey = json.loads((EXAMPLES / "survey_statistics.json").read_text(encoding="utf-8"))

    counts = {
        "Review entities": len(review["entities"]),
        "Image labels": len(image["labels"]),
        "Call key phrases": len(call["key_phrases"]),
        "Top survey issues": len(survey["top_issues"]),
    }
    confidences = {
        "Review sentiment": max(review["sentiment_scores"].values()),
        "Image labels": np.mean([item["Confidence"] / 100 for item in image["labels"]]),
        "Call sentiment": max(call["sentiment_scores"].values()),
        "Survey satisfaction": survey["avg_satisfaction"] / 5,
    }

    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.6), facecolor="white")
    axes[0].bar(counts.keys(), counts.values(), color=["#245a86", "#5f8f66", "#c8744a", "#7c60b8"])
    axes[0].set_title("Extracted signals per modality", fontsize=13, weight="bold")
    axes[0].set_ylabel("Count")
    axes[0].tick_params(axis="x", rotation=18)
    axes[0].grid(axis="y", alpha=0.25, linestyle="--")

    axes[1].bar(confidences.keys(), confidences.values(), color=["#245a86", "#5f8f66", "#c8744a", "#7c60b8"])
    axes[1].set_title("Confidence / score snapshot", fontsize=13, weight="bold")
    axes[1].set_ylim(0, 1.05)
    axes[1].tick_params(axis="x", rotation=18)
    axes[1].grid(axis="y", alpha=0.25, linestyle="--")

    fig.suptitle("Multimodal processing summary", fontsize=18, fontweight="bold", y=0.98)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.85, bottom=0.18, wspace=0.22)

    out_path = FIGURES / "aws_multimodal_processing_summary.png"
    fig.savefig(out_path, dpi=260, bbox_inches="tight")
    plt.close(fig)
    return out_path


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    paths = [build_architecture_figure(), build_quality_dashboard(), build_multimodal_summary()]
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
