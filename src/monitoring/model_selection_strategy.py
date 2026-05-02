from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "model_selection_strategy.json"


def create_model_selection_strategy(results_df: pd.DataFrame) -> dict:
    model_scores = results_df.groupby("model_id").agg({"latency": "mean", "similarity_score": "mean"}).reset_index()
    max_latency = model_scores["latency"].max()
    model_scores["latency_score"] = 1 - (model_scores["latency"] / max_latency)
    model_scores["overall_score"] = 0.7 * model_scores["similarity_score"] + 0.3 * model_scores["latency_score"]
    model_scores = model_scores.sort_values("overall_score", ascending=False)
    return {
        "primary_model": model_scores.iloc[0]["model_id"],
        "fallback_models": model_scores.iloc[1:]["model_id"].tolist(),
        "model_scores": model_scores.to_dict(orient="records"),
    }


def main() -> None:
    results_df = pd.DataFrame(
        [
            {"model_id": "anthropic.claude-3-sonnet", "latency": 1320, "similarity_score": 0.91},
            {"model_id": "anthropic.claude-3-haiku", "latency": 780, "similarity_score": 0.83},
            {"model_id": "amazon.titan-text-express-v1", "latency": 650, "similarity_score": 0.77},
        ]
    )
    strategy = create_model_selection_strategy(results_df)
    CONFIG_PATH.write_text(json.dumps(strategy, indent=2), encoding="utf-8")
    print(json.dumps(strategy, indent=2))


if __name__ == "__main__":
    main()
