
"""
CogniStream - Mock Slack Activity Extractor

Generates synthetic Slack activity events and saves them as JSON.
"""

import json
from datetime import datetime, timedelta, timezone

from src.config import RAW_DATA_DIR, PROJECT_NAME


def generate_mock_slack_events():
    """Generate synthetic Slack activity events."""

    current_time = datetime.now(timezone.utc)

    activities = [
        ("message", "DEV001", "development", "Shared a code update"),
        ("mention", "DEV002", "backend", "Mentioned a developer for review"),
        ("notification", "DEV001", "general", "Received a project notification"),
        ("message", "DEV003", "testing", "Shared testing results"),
        ("mention", "DEV001", "development", "Received a question about a pull request"),
        ("notification", "DEV002", "backend", "Received a build notification"),
        ("message", "DEV002", "general", "Shared a team update"),
        ("mention", "DEV003", "testing", "Mentioned a developer about a test failure"),
    ]

    events = []

    for index, (event_type, developer_id, channel, description) in enumerate(activities):
        event = {
            "event_id": f"SL-{index + 1:03d}",
            "source": "slack",
            "event_type": event_type,
            "developer_id": developer_id,
            "channel": channel,
            "timestamp": (
                current_time - timedelta(minutes=index * 15)
            ).isoformat(),
            "description": description,
            "project": PROJECT_NAME,
        }

        events.append(event)

    return events


def save_events(events):
    """Save Slack activity events as JSON."""

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RAW_DATA_DIR / "slack_activity.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(events, file, indent=4)

    return output_file


def main():
    print("Starting CogniStream Slack extractor...")

    events = generate_mock_slack_events()
    output_file = save_events(events)

    print(f"Generated events: {len(events)}")
    print(f"Output file: {output_file}")
    print("Slack extraction completed successfully!")


if __name__ == "__main__":
    main()
