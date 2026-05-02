from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


RATING_MAP = {
    "Very Dissatisfied": 1,
    "Dissatisfied": 2,
    "Neutral": 3,
    "Satisfied": 4,
    "Very Satisfied": 5,
}


def generate_summary(row: pd.Series) -> str:
    overall = row["overall_satisfaction_num"]
    if overall >= 4:
        level = "satisfied"
    elif overall == 3:
        level = "neutral"
    else:
        level = "dissatisfied"

    parts = [f"Customer {row['customer_id']} was {level} overall with the experience."]
    if "product_rating_num" in row:
        parts.append(f"They rated the product {int(row['product_rating_num'])}/5.")
    if "service_rating_num" in row:
        parts.append(f"They rated customer service {int(row['service_rating_num'])}/5.")
    if pd.notna(row.get("improvement_area")):
        parts.append(f"They suggested improvements in {row['improvement_area']}.")
    if pd.notna(row.get("comments")) and str(row["comments"]).strip():
        parts.append(f"Additional comment: {row['comments']}")
    return " ".join(parts)


def process_survey_data(input_path: Path, output_path: Path) -> None:
    df = pd.read_csv(input_path / "surveys.csv")
    df = df.dropna(subset=["customer_id", "survey_date"]).copy()

    for column in df.columns:
        if "satisfaction" in column.lower() or "rating" in column.lower():
            mapped = df[column].map(RATING_MAP)
            if mapped.notna().any():
                df[f"{column}_num"] = mapped.fillna(df[column])

    summary_stats = {
        "total_surveys": int(len(df)),
        "avg_satisfaction": round(float(df["overall_satisfaction_num"].mean()), 3),
        "sentiment_distribution": df["overall_satisfaction_num"].value_counts().sort_index().to_dict(),
        "top_issues": df["improvement_area"].value_counts().head(3).to_dict(),
    }

    summaries = []
    for _, row in df.iterrows():
        summaries.append(
            {
                "customer_id": row["customer_id"],
                "survey_date": row["survey_date"],
                "summary_text": generate_summary(row),
                "ratings": {
                    key: row[key]
                    for key in row.index
                    if key.endswith("_num") and ("rating" in key.lower() or "satisfaction" in key.lower())
                },
                "comments": row.get("comments", ""),
            }
        )

    output_path.mkdir(parents=True, exist_ok=True)
    (output_path / "survey_summaries.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    (output_path / "survey_statistics.json").write_text(json.dumps(summary_stats, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-path", type=Path, default=Path("/opt/ml/processing/input"))
    parser.add_argument("--output-path", type=Path, default=Path("/opt/ml/processing/output"))
    args = parser.parse_args()
    process_survey_data(args.input_path, args.output_path)


if __name__ == "__main__":
    main()
