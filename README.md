# CogniStream
## Developer Flow-State & Cognitive Load Analytics

CogniStream is a data analytics project designed to understand developer productivity by analyzing activity events, focus sessions, interruptions, and context switching.

## Problem Statement

Traditional engineering productivity metrics often focus on commits and completed tasks. These metrics do not fully explain interruptions or the loss of uninterrupted development time.

CogniStream aims to identify these patterns using developer activity data and analytical techniques.

## Project Objectives

- Collect developer activity events from multiple sources.
- Clean and validate event datasets.
- Analyze uninterrupted focus sessions.
- Identify interruption triggers.
- Measure context-switching patterns.
- Build an interactive analytics dashboard.
- Generate actionable insights for engineering teams.

## Technology Stack

- Python
- Apache Airflow
- ClickHouse
- Polars
- React
- Tremor.js
- FastAPI

## Data Sources

- GitHub
- Slack
- Jira
- VSCode ActivityWatch

Initial development will use mock API responses and synthetic developer activity events. No private company or developer data is required.

## Target Architecture

Data Sources -> Python Extraction -> Apache Airflow
-> Polars Processing -> ClickHouse -> FastAPI
-> React + Tremor.js Dashboard

## Repository Structure

```text
CogniStream/
├── src/
│   ├── extractors/
│   ├── processing/
│   └── database/
├── dags/
├── data/
│   ├── raw/
│   └── processed/
├── frontend/
├── docs/
├── tests/
├── .gitignore
└── README.md
```

## Project Status

**Current milestone:** Project initialization and architecture documentation.

## Internship

- Organization: Infotact Solutions
- Role: Data Associate L1 Intern
- Domain: Data Analytics
- Project period: 14 December 2026 – 14 January 2027
