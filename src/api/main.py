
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
