"""Generate a deterministic, realistic synthetic CogniStream demo dataset.

Run: python -m src.processing.generate_demo_dataset
This replaces the raw demo JSON files; it does not touch ClickHouse.
"""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from src.config import RAW_DATA_DIR, PROJECT_NAME

DEVELOPERS = ["DEV001", "DEV002", "DEV003", "DEV004", "DEV005"]
GITHUB_TYPES = ["commit", "pull_request", "issue", "review"]
SLACK_TYPES = ["message", "mention", "notification"]


def generate_dataset(days: int = 30, seed: int = 42):
    rng = random.Random(seed)
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = now - timedelta(days=days - 1)
    github, slack = [], []
    counters = {"github": 0, "slack": 0}
    gh_descriptions = {
        "commit": ["Implemented API validation", "Refactored event processor", "Fixed dashboard data mapping", "Added analytical query", "Improved error handling"],
        "pull_request": ["Opened analytics feature pull request", "Updated review changes", "Prepared database integration PR"],
        "issue": ["Reported data quality issue", "Created dashboard enhancement issue", "Tracked API performance concern"],
        "review": ["Reviewed backend changes", "Approved event schema update", "Requested changes to analytics query"],
    }
    sl_descriptions = {
        "message": ["Shared a development update", "Discussed implementation approach", "Posted testing results", "Coordinated a code review"],
        "mention": ["Requested a pull request review", "Asked for help with a failing test", "Mentioned a developer about an API change"],
        "notification": ["Received a build notification", "Received a deployment alert", "Received a project notification"],
    }
    channels = ["development", "backend", "frontend", "testing", "releases"]

    for day_index in range(days):
        day = start + timedelta(days=day_index)
        weekday_factor = 0.45 if day.weekday() >= 5 else 1.0
        for dev_index, dev in enumerate(DEVELOPERS):
            # Deliberately varied workload, not a productivity score.
            base = [5, 4, 3, 4, 2][dev_index]
            gh_count = max(1, int(rng.randint(base, base + 3) * weekday_factor))
            slack_count = max(1, int(rng.randint(3, 7) * weekday_factor))
            for _ in range(gh_count):
                counters["github"] += 1
                kind = rng.choices(GITHUB_TYPES, weights=[55, 18, 12, 15])[0]
                hour = rng.choice([9, 10, 11, 13, 14, 15, 16, 17])
                minute = rng.randrange(60)
                ts = day.replace(hour=hour, minute=minute) + timedelta(minutes=rng.randrange(0, 20))
                github.append({
                    "event_id": f"GH-{counters['github']:05d}", "source": "github",
                    "event_type": kind, "developer_id": dev,
                    "repository": PROJECT_NAME, "timestamp": ts.isoformat(),
                    "description": rng.choice(gh_descriptions[kind]),
                })
            # Create occasional concentrated communication bursts for analysis.
            burst_day = (day_index + dev_index) % 4 == 0
            for event_index in range(slack_count):
                counters["slack"] += 1
                if burst_day and event_index < 3:
                    hour, minute = 10 + (dev_index % 3), 5 + event_index * 4
                else:
                    hour = rng.choice([9, 10, 11, 12, 14, 15, 16, 17])
                    minute = rng.randrange(60)
                kind = rng.choices(SLACK_TYPES, weights=[58, 22, 20])[0]
                ts = day.replace(hour=hour, minute=minute) + timedelta(minutes=minute % 7)
                slack.append({
                    "event_id": f"SL-{counters['slack']:05d}", "source": "slack",
                    "event_type": kind, "developer_id": dev,
                    "channel": rng.choice(channels), "project": PROJECT_NAME,
                    "timestamp": ts.isoformat(),
                    "description": rng.choice(sl_descriptions[kind]),
                })
    github.sort(key=lambda x: x["timestamp"])
    slack.sort(key=lambda x: x["timestamp"])
    return github, slack


def main():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    github, slack = generate_dataset()
    for name, data in (("github_activity.json", github), ("slack_activity.json", slack)):
        with (RAW_DATA_DIR / name).open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    print(f"Generated {len(github)} GitHub + {len(slack)} Slack events ({len(github)+len(slack)} total).")
    print(f"Developers: {', '.join(DEVELOPERS)}")
    print(f"Output: {RAW_DATA_DIR}")

if __name__ == "__main__":
    main()
