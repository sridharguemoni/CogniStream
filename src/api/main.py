
import os

import clickhouse_connect
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="CogniStream API",
    description="Developer Flow-State and Cognitive Load Analytics",
    version="1.0.0",
)

# Allow the React development server to access the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db_client():
    password = os.getenv("CLICKHOUSE_PASSWORD")

    if not password:
        raise HTTPException(
            status_code=503,
            detail="ClickHouse password is not configured.",
        )

    try:
        return clickhouse_connect.get_client(
            host="127.0.0.1",
            port=8123,
            username="default",
            password=password,
            database="cognistream",
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to ClickHouse.",
        )


@app.get("/")
def home():
    return {
        "project": "CogniStream",
        "message": "Developer Analytics API is running",
        "docs": "/docs",
    }


@app.get("/api/overview")
def get_overview():
    client = get_db_client()

    try:
        result = client.query("""
            SELECT
                count() AS total_events,
                countIf(source = 'github') AS github_events,
                countIf(source = 'slack') AS slack_events,
                uniqExact(developer_id) AS total_developers,
                countIf(
                    source = 'slack'
                    AND event_type IN ('mention', 'notification')
                ) AS interruption_signals
            FROM developer_activity
        """)

        row = result.result_rows[0]

        return {
            "total_events": row[0],
            "github_events": row[1],
            "slack_events": row[2],
            "total_developers": row[3],
            "interruption_signals": row[4],
        }
    finally:
        client.close()


@app.get("/api/developers")
def get_developers():
    client = get_db_client()

    try:
        result = client.query("""
            SELECT
                developer_id,
                count() AS total_events,
                countIf(source = 'github') AS github_events,
                countIf(source = 'slack') AS slack_events,
                countIf(
                    source = 'slack'
                    AND event_type IN ('mention', 'notification')
                ) AS interruption_signals
            FROM developer_activity
            GROUP BY developer_id
            ORDER BY total_events DESC
        """)

        columns = result.column_names

        return [
            dict(zip(columns, row))
            for row in result.result_rows
        ]
    finally:
        client.close()


@app.get("/api/interruptions")
def get_interruptions():
    client = get_db_client()

    try:
        result = client.query("""
            SELECT
                developer_id,
                countIf(event_type IN ('mention', 'notification'))
                    AS interruption_signals,
                countIf(event_type = 'message') AS messages,
                count() AS total_slack_events
            FROM developer_activity
            WHERE source = 'slack'
            GROUP BY developer_id
            ORDER BY interruption_signals DESC
        """)

        columns = result.column_names

        return [
            dict(zip(columns, row))
            for row in result.result_rows
        ]
    finally:
        client.close()


@app.get("/api/activity")
def get_activity(
    developer_id: str | None = None,
    source: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
):
    client = get_db_client()

    try:
        conditions = []
        parameters = {}

        if developer_id:
            conditions.append("developer_id = {developer_id:String}")
            parameters["developer_id"] = developer_id

        if source:
            conditions.append("source = {source:String}")
            parameters["source"] = source

        where_clause = (
            "WHERE " + " AND ".join(conditions)
            if conditions else ""
        )

        query = f"""
            SELECT
                event_id,
                source,
                event_type,
                developer_id,
                timestamp,
                description,
                context
            FROM developer_activity
            {where_clause}
            ORDER BY timestamp DESC
            LIMIT {limit}
        """

        result = client.query(query, parameters=parameters)
        columns = result.column_names

        records = []
        for row in result.result_rows:
            record = dict(zip(columns, row))
            record["timestamp"] = str(record["timestamp"])
            records.append(record)

        return records
    finally:
        client.close()


@app.get("/api/analytics/daily")
def get_daily_analytics(days: int = Query(default=30, ge=1, le=90)):
    """Daily GitHub/Slack volume for the selected rolling window."""
    client = get_db_client()
    try:
        result = client.query("""
            SELECT toDate(timestamp) AS activity_date,
                   countIf(source = 'github') AS github_events,
                   countIf(source = 'slack') AS slack_events,
                   count() AS total_events,
                   uniqExact(developer_id) AS active_developers
            FROM developer_activity
            WHERE timestamp >= now() - INTERVAL {days:UInt32} DAY
            GROUP BY activity_date
            ORDER BY activity_date
        """, parameters={"days": days})
        return [
            {"date": str(row[0]), "github_events": row[1],
             "slack_events": row[2], "total_events": row[3],
             "active_developers": row[4]}
            for row in result.result_rows
        ]
    finally:
        client.close()


@app.get("/api/analytics/hourly")
def get_hourly_analytics():
    """Communication volume by hour of day (UTC)."""
    client = get_db_client()
    try:
        result = client.query("""
            SELECT toHour(timestamp) AS hour,
                   count() AS total_events,
                   countIf(event_type = 'message') AS messages,
                   countIf(event_type = 'mention') AS mentions,
                   countIf(event_type = 'notification') AS notifications
            FROM developer_activity
            WHERE source = 'slack'
            GROUP BY hour ORDER BY hour
        """)
        return [dict(zip(result.column_names, row)) for row in result.result_rows]
    finally:
        client.close()


@app.get("/api/analytics/bursts")
def get_communication_bursts(
    window_minutes: int = Query(default=30, ge=5, le=120),
    minimum_events: int = Query(default=3, ge=2, le=20),
):
    """Find Slack activity windows with concentrated communication.

    These are candidate interruption windows, not proof of cognitive impact.
    """
    client = get_db_client()
    try:
        result = client.query("""
            SELECT developer_id,
                   toStartOfInterval(timestamp, toIntervalMinute({window:UInt32})) AS window_start,
                   count() AS slack_events,
                   countIf(event_type = 'mention') AS mentions,
                   countIf(event_type = 'notification') AS notifications,
                   countIf(event_type = 'message') AS messages
            FROM developer_activity
            WHERE source = 'slack'
            GROUP BY developer_id, window_start
            HAVING slack_events >= {minimum:UInt32}
            ORDER BY slack_events DESC, window_start DESC
            LIMIT 100
        """, parameters={"window": window_minutes, "minimum": minimum_events})
        return [
            {"developer_id": row[0], "window_start": str(row[1]),
             "slack_events": row[2], "mentions": row[3],
             "notifications": row[4], "messages": row[5],
             "window_minutes": window_minutes}
            for row in result.result_rows
        ]
    finally:
        client.close()


@app.get("/api/analytics/developer-detail")
def get_developer_detail(developer_id: str = Query(..., min_length=1, max_length=32)):
    """Return source/type mix and recent activity for one developer."""
    client = get_db_client()
    try:
        summary = client.query("""
            SELECT count() AS total_events,
                   countIf(source = 'github') AS github_events,
                   countIf(source = 'slack') AS slack_events,
                   countIf(source = 'slack' AND event_type IN ('mention','notification')) AS signal_events,
                   countIf(source = 'slack' AND event_type = 'message') AS messages
            FROM developer_activity WHERE developer_id = {developer_id:String}
        """, parameters={"developer_id": developer_id}).result_rows[0]
        types = client.query("""
            SELECT source, event_type, count() AS event_count
            FROM developer_activity WHERE developer_id = {developer_id:String}
            GROUP BY source, event_type ORDER BY event_count DESC
        """, parameters={"developer_id": developer_id})
        return {
            "developer_id": developer_id,
            "summary": dict(zip(["total_events", "github_events", "slack_events", "signal_events", "messages"], summary)),
            "event_types": [dict(zip(types.column_names, row)) for row in types.result_rows],
        }
    finally:
        client.close()
