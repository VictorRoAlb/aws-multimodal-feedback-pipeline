from __future__ import annotations

import json
from pathlib import Path

import boto3


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "cloudwatch_dashboard.json"


def main() -> None:
    cloudwatch = boto3.client("cloudwatch")
    dashboard_body = CONFIG_PATH.read_text(encoding="utf-8")
    response = cloudwatch.put_dashboard(DashboardName="CustomerFeedbackQuality", DashboardBody=dashboard_body)
    print(json.dumps(response, indent=2))


if __name__ == "__main__":
    main()
