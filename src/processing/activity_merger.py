
"""
CogniStream - Unified Activity Merger

Combines GitHub and Slack activity events
into a single chronological dataset.
"""

import json
from datetime import datetime

from src.config import RAW_DATA_DIR, PROCESSED_DATA_DIR


def load_events(file_path):
    """Load activity events from a JSON file."""

    with file_path.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not isinstance(events, list):
        raise ValueError(f"Expected a list of events in {file_path.name}")

    return events


def standardize_event(event):
    """Convert different source events into a common structure."""

    required_fields = [
        "event_id",
        "source",
        "event_type",
        "developer_id",
        "timestamp",
        "description",
    ]

    for field in required_fields:
        if field not in event:
            raise ValueError(f"Missing required field: {field}")

    standardized_event = {
        "event_id": event["event_id"],
        "source": event["source"],
        "event_type": event["event_type"],
        "developer_id": event["developer_id"],
        "timestamp": event["timestamp"],
        "description": event["description"],
        "context": event.get("repository")
        or event.get("project")
        or event.get("channel"),
        "metadata": {
            "repository": event.get("repository"),
            "project": event.get("project"),
            "channel": event.get("channel"),
        },
    }

    return standardized_event


def merge_activity_events():
    """Combine GitHub and Slack activity events."""

    github_file = RAW_DATA_DIR / "github_activity.json"
    slack_file = RAW_DATA_DIR / "slack_activity.json"

    github_events = load_events(github_file)
    slack_events = load_events(slack_file)

    all_events = github_events + slack_events

    unified_events = [
        standardize_event(event)
        for event in all_events
    ]

    # Sort events from oldest to newest
    unified_events.sort(
        key=lambda event: datetime.fromisoformat(event["timestamp"])
    )

    return unified_events


def save_unified_events(events):
    """Save the unified activity dataset."""

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = PROCESSED_DATA_DIR / "unified_activity.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(events, file, indent=4)

    return output_file


def main():
    print("Starting CogniStream activity merger...")

    unified_events = merge_activity_events()

    output_file = save_unified_events(unified_events)

    github_count = sum(
        event["source"] == "github"
        for event in unified_events
    )

    slack_count = sum(
        event["source"] == "slack"
        for event in unified_events
    )

    print(f"GitHub events: {github_count}")
    print(f"Slack events: {slack_count}")
    print(f"Total unified events: {len(unified_events)}")
    print(f"Output file: {output_file}")
    print("Activity merging completed successfully!")


if __name__ == "__main__":
    main()

