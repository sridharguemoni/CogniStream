
"""
CogniStream - Mock GitHub Activity Extractor
Generates synthetic developer activity and saves it as JSON.
"""

import json
from datetime import datetime, timedelta, timezone

from src.config import RAW_DATA_DIR, PROJECT_NAME


def generate_mock_github_events():
    """Generate synthetic GitHub activity events."""

    current_time = datetime.now(timezone.utc)

    activities = [
        ("commit", "DEV001", "Initial analytics implementation"),
        ("pull_request", "DEV002", "Created a pull request"),
        ("issue", "DEV001", "Reported a validation issue"),
        ("commit", "DEV003", "Updated extraction logic"),
        ("review", "DEV002", "Reviewed a pull request"),
        ("commit", "DEV001", "Fixed a processing bug"),
        ("issue", "DEV003", "Created an improvement issue"),
        ("commit", "DEV002", "Updated project documentation"),
    ]

    events = []

    for index, (event_type, developer_id, description) in enumerate(activities):
        event = {
            "event_id": f"GH-{index + 1:03d}",
            "source": "github",
            "event_type": event_type,
            "developer_id": developer_id,
            "repository": PROJECT_NAME,
            "timestamp": (
                current_time - timedelta(minutes=index * 20)
            ).isoformat(),
            "description": description,
        }

        events.append(event)

    return events


def save_events(events):
    """Save events in JSON format."""

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RAW_DATA_DIR / "github_activity.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(events, file, indent=4)

    return output_file


def main():
    print(f"Starting {PROJECT_NAME} GitHub extractor...")

    events = generate_mock_github_events()
    output_file = save_events(events)

    print(f"Generated events: {len(events)}")
    print(f"Output file: {output_file}")
    print("Extraction completed successfully!")


if __name__ == "__main__":
    main()
