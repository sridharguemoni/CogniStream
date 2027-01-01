import os
import json
from pathlib import Path

import clickhouse_connect


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "unified_activity.json"


def load_activity():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        events = json.load(file)

    client = clickhouse_connect.get_client(
        host="127.0.0.1",

        port=8123,
        username="default",
        password=os.environ["CLICKHOUSE_PASSWORD"],
        database="cognistream",
    )

    rows = [
        (
            event["event_id"],
            event["source"],
            event["event_type"],
            event["developer_id"],
            event["timestamp"].replace("T", " ").replace("+00:00", ""),
            event["description"],
            event["context"],
            json.dumps(event["metadata"]),
        )
        for event in events
    ]

    # Replace the demo snapshot to keep reruns idempotent (avoid duplicate rows).
    client.command("TRUNCATE TABLE developer_activity")

    client.insert(
        "developer_activity",
        rows,
        column_names=[
            "event_id",
            "source",
            "event_type",
            "developer_id",
            "timestamp",
            "description",
            "context",
            "metadata",
        ],
    )

    print(f"Successfully inserted {len(rows)} events into ClickHouse.")

    client.close()


if __name__ == "__main__":
    load_activity()
