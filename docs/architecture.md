# CogniStream — System Architecture

## 1. Project Overview

CogniStream analyzes developer activity events to understand focus sessions, interruptions, and context switching. The goal is to provide engineering managers with evidence-based insights into developer experience rather than relying only on output metrics.

## 2. Data Sources

The planned event sources are:

- **GitHub:** commit and repository activity events.
- **Slack:** message and notification events.
- **Jira:** issue and task activity events.
- **VSCode ActivityWatch:** IDE activity events.

For the initial implementation, these sources will be represented by mock API responses and synthetic data. Real credentials and private employee data are not required.

## 3. Data Extraction

Python extraction scripts will retrieve or generate source-specific events and convert them into a consistent event format.

## 4. Workflow Orchestration

Apache Airflow will schedule and coordinate extraction and processing tasks using Directed Acyclic Graphs (DAGs).

## 5. Data Processing

Polars will be used to:

- Clean incoming event records.
- Validate required fields and data types.
- Normalize timestamps and source names.
- Prepare event data for analytical storage.
- Calculate focus-session and interruption metrics.

## 6. Data Storage

ClickHouse will store timestamped developer events in an analytical schema optimized for time-based queries.

## 7. Backend API

FastAPI will expose aggregated analytics through API endpoints so the frontend can retrieve dashboard data.

## 8. Frontend Dashboard

React and Tremor.js will provide an interactive interface for displaying:

- Developer activity metrics.
- IDE usage.
- Uninterrupted focus sessions.
- Interruption counts and sources.
- Context-switching patterns.

## 9. Expected Outcome

The expected outcome is an integrated analytics dashboard that helps users explore developer activity and understand patterns associated with interruptions and focused work.

## 10. Development Note

Metrics such as focus time lost and context-switching tax will be defined transparently during implementation. They will be calculated from the available event data and documented assumptions; they will not be presented as measured facts when the dataset does not support them.
